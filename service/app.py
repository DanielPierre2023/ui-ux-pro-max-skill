"""
UI/UX Pro Max design API - WSGI application (Python standard library only).

Wraps the unchanged engine in src/ui-ux-pro-max/scripts so the fork can be
synced with upstream without conflicts. Deployed on Vercel via api/index.py;
also runnable locally with `python -m service.app` for testing.

Endpoints (JSON in, JSON out):
  GET  /api/health          public liveness probe
  GET  /api/meta            domains, stacks, dial ranges, limits
  POST /api/design-system   full design system for a product brief
  POST /api/tokens          design tokens only (css and/or dtcg)
  POST /api/search          one-domain lookup (style, color, ux, ...)
  POST /api/stack           stack-specific implementation guidance

Configuration (environment variables, set in the Vercel dashboard):
  UIPRO_API_KEYS          required; comma-separated keys (several = rotation)
  UIPRO_ALLOWED_ORIGINS   optional; comma-separated origins for browser CORS
"""

import hmac
import json
import re
import threading
from contextlib import contextmanager
import os
import sys
import time
import traceback
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENGINE_DIR = ROOT / "src" / "ui-ux-pro-max" / "scripts"
if str(ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(ENGINE_DIR))

from core import AVAILABLE_STACKS, CSV_CONFIG, RTL_LEVEL_CHOICES, search, search_stack  # noqa: E402
from design_system import (  # noqa: E402
    build_design_tokens, format_markdown, format_tokens_css, generate_design_system,
)

import design_system as _engine  # noqa: E402
from service.product_finder import PRODUCT_TYPES, _normalize, resolve  # noqa: E402
from service import palettes as pal  # noqa: E402
from service.user_colors import parse_brand_colors, parse_colors  # noqa: E402
from service.directions import directions_for  # noqa: E402
from service.render import detect_lang, render_page, tailwind_theme, tokens_css  # noqa: E402

MOOD_TAGS = sorted({t for fam in pal.FAMILIES.values()
                    for opt in fam["palettes"] + fam["fonts"] for t in opt["tags"]})

# The engine picks the product type from a single search(query, "product")
# call, and style, colors and fonts all follow from it. Words like "modern"
# can pull that search to a different product, so when the product type is
# known (chosen or recognised) we pin that one lookup to the exact type name
# (all 194 names self-match). The engine files stay untouched, so upstream
# "Sync fork" keeps working. The lock keeps the swap private to one request.
_ENGINE_LOCK = threading.Lock()


@contextmanager
def _engine_with_product(product_type):
    with _ENGINE_LOCK:
        if not product_type:
            yield
            return
        original = _engine.search

        def pinned(query, domain=None, *args, **kwargs):
            if domain == "product":
                return original(product_type, "product", *args, **kwargs)
            return original(query, domain, *args, **kwargs)

        _engine.search = pinned
        try:
            yield
        finally:
            _engine.search = original

API_VERSION = "2.0.0"
MAX_BODY_BYTES = 8 * 1024
MAX_QUERY_CHARS = 200
MAX_NAME_CHARS = 80
MAX_RESULTS_LIMIT = 20
DEFAULT_RESULTS = 3
DOMAINS = sorted(CSV_CONFIG.keys())
STACKS = sorted(AVAILABLE_STACKS)
RTL_LEVELS = sorted(level for level in RTL_LEVEL_CHOICES if level != "all")
TOKEN_FORMATS = ("css", "dtcg")
TEXT_FORMATS = ("json", "markdown")


class ApiError(Exception):
    def __init__(self, status, code, message):
        super().__init__(message)
        self.status = status
        self.code = code
        self.message = message


STATUS_TEXT = {
    200: "200 OK", 204: "204 No Content", 400: "400 Bad Request",
    401: "401 Unauthorized", 404: "404 Not Found", 405: "405 Method Not Allowed",
    413: "413 Payload Too Large", 415: "415 Unsupported Media Type",
    500: "500 Internal Server Error", 503: "503 Service Unavailable",
}


# ---------------------------------------------------------------- config

def _csv_env(name):
    return [item.strip() for item in os.environ.get(name, "").split(",") if item.strip()]


def _engine_commit():
    return os.environ.get("VERCEL_GIT_COMMIT_SHA", "")[:7] or "local"


# ---------------------------------------------------------------- validation

def _string(body, key, required=False, max_len=MAX_QUERY_CHARS):
    value = body.get(key)
    if value is None:
        if required:
            raise ApiError(400, "missing_field", f"'{key}' is required")
        return None
    if not isinstance(value, str):
        raise ApiError(400, "invalid_field", f"'{key}' must be a string")
    value = " ".join(value.split())
    if required and not value:
        raise ApiError(400, "missing_field", f"'{key}' must not be empty")
    if len(value) > max_len:
        raise ApiError(400, "invalid_field", f"'{key}' must be at most {max_len} characters")
    return value or None


def _int(body, key, low, high, default=None):
    value = body.get(key, default)
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, int) or not low <= value <= high:
        raise ApiError(400, "invalid_field", f"'{key}' must be an integer from {low} to {high}")
    return value


def _choice(body, key, choices, default=None):
    value = body.get(key, default)
    if value is None:
        return None
    if value not in choices:
        raise ApiError(400, "invalid_field", f"'{key}' must be one of: {', '.join(choices)}")
    return value


def _bool(body, key, default=False):
    value = body.get(key, default)
    if not isinstance(value, bool):
        raise ApiError(400, "invalid_field", f"'{key}' must be true or false")
    return value


def _product_type(body):
    value = body.get("product_type")
    if value in (None, ""):
        return None
    if value not in PRODUCT_TYPES:
        raise ApiError(400, "invalid_field",
                       "'product_type' must be one of the names listed in GET /api/meta (product_types)")
    return value


def _brand_colors(body):
    value = body.get("brand_colors")
    if value in (None, [], ""):
        return None
    if isinstance(value, str):
        value = [v for v in re.split(r"[,;]", value) if v.strip()]
    if not isinstance(value, list) or not 1 <= len(value) <= 3 or not all(isinstance(v, str) for v in value):
        raise ApiError(400, "invalid_field", "'brand_colors' must be 1-3 colors (hex like #002B7F or names like 'navy', 'roșu')")
    try:
        return parse_brand_colors(value)
    except ValueError as exc:
        raise ApiError(400, "invalid_field", f"'brand_colors' has an unknown color: {exc}")


def _reject_unknown(body, allowed):
    unknown = sorted(set(body) - set(allowed))
    if unknown:
        raise ApiError(400, "unknown_field", f"Unknown field(s): {', '.join(unknown)}")


def _results_meta(result):
    count = result.get("count", len(result.get("results", [])))
    return {"found": count > 0, "count": count}


# ---------------------------------------------------------------- handlers

DS_FIELDS = ("query", "product_type", "brand_colors", "palette", "direction_index", "page_lang", "project_name", "variance", "motion", "density",
             "tokens", "format", "include_preview", "lang", "direction")


def _design_system_args(body):
    return {
        "query": _string(body, "query", required=True),
        "product_type": _product_type(body),
        "brand_colors": _brand_colors(body),
        "palette": _string(body, "palette", max_len=40),
        "direction_index": _int(body, "direction_index", 0, 2),
        "page_lang": _choice(body, "page_lang", ("en", "ro")),
        "project_name": _string(body, "project_name", max_len=MAX_NAME_CHARS),
        "variance": _int(body, "variance", 1, 10),
        "motion": _int(body, "motion", 1, 10),
        "density": _int(body, "density", 1, 10),
        "lang": _string(body, "lang", max_len=20),
        "direction": _choice(body, "direction", ("ltr", "rtl")),
    }


def _generate(args):
    """Resolve the product type (EN/RO finder or explicit choice), then run the engine.

    Returns (design_system, match). match.method is one of:
      selected   - caller passed product_type
      recognized - the EN/RO product finder recognised it from the brief
      engine     - the engine's own matcher found it
      generic    - nothing matched; the engine used its generic fallback profile
    """
    engine_query, match = resolve(args["query"], args.get("product_type"))
    with _engine_with_product(match["product_type"]):
        ds = generate_design_system(
            engine_query, args["project_name"] or args["query"][:MAX_NAME_CHARS], "markdown",
            variance=args["variance"], motion=args["motion"], density=args["density"],
            lang=args.get("lang"), direction=args.get("direction"),
        )["design_system"]
    category = ds.get("category")
    if match["method"] == "engine":
        if category and category != "General":
            match["product_type"] = category
        else:
            match["method"] = "generic"
    match["category"] = category
    design = _apply_design(ds, args, match)
    return ds, match, design


def _moods(query, translated):
    words = set(_normalize(query).split())
    return list(dict.fromkeys(list(translated) + [t for t in MOOD_TAGS if t in words]))


def _apply_design(ds, args, match):
    """Replace engine colors/fonts with the user's colors or a curated palette."""
    moods = _moods(args["query"], match.get("translated_moods", []))
    parsed = parse_colors(args["query"])
    explicit = args.get("brand_colors")
    user = explicit or parsed["colors"]
    avoid = parsed["avoid"]
    fam_id, fam_label, colors, pal_name, mode, fonts, options, font_options = pal.curated(
        match.get("product_type"), moods, avoid, args.get("palette"), family=match.get("family_hint"))
    if args.get("palette") and pal_name != args["palette"]:
        raise ApiError(400, "invalid_field", f"'palette' must be one of: {', '.join(o['name'] for o in options)}")
    source = "curated"
    if user:
        source = "user"
        chroma = [c for c in user if not pal.is_near_white(c)]
        whites = [c for c in user if pal.is_near_white(c)]
        mode = "dark" if "dark" in moods else "light"
        if not chroma:  # only white given: keep curated hues on a pure white page
            colors = pal.build_palette(colors["primary"], colors["secondary"], colors["accent"],
                                       background="#FFFFFF", mode="light")
        else:
            primary = chroma[0]
            secondary = chroma[1] if len(chroma) > 1 else None
            accent = chroma[2] if len(chroma) > 2 else (chroma[1] if len(chroma) > 1 else colors["accent"])
            colors = pal.build_palette(primary, secondary, accent,
                                       background="#FFFFFF" if whites and mode == "light" else None,
                                       mode=mode)
        label = parsed["flag"] + " flag" if parsed["flag"] and not explicit else ", ".join(user)
        colors["notes"] = f"Your colors ({label}); neutrals and text colors derived and contrast-checked"
        pal_name = "Your colors"
    dirs = directions_for(fam_id, moods, user_colors=user or None, avoid=avoid,
                          palette_override=None if user else args.get("palette"),
                          product_type=match.get("product_type"))
    chosen = dirs[args.get("direction_index") or 0]
    if not args.get("palette") or user:
        colors, fonts, mode = chosen["colors"], chosen["typography"], chosen["mode"]
        if not user:
            pal_name = chosen["palette_name"]
        else:
            colors["notes"] = colors.get("notes") or "Your colors"
    else:
        fonts = chosen["typography"]
    ds["colors"] = colors
    ds["color_mode"] = mode
    ds["typography"] = fonts
    ds["layout"] = chosen["layout"]
    ds["direction"] = chosen["name"]
    checks = {
        "text_on_background": (colors["foreground"], colors["background"]),
        "text_on_card": (colors["card_foreground"], colors["card"]),
        "muted_text": (colors["muted_foreground"], colors["background"]),
        "on_primary": (colors["on_primary"], colors["primary"]),
        "on_secondary": (colors["on_secondary"], colors["secondary"]),
        "on_accent": (colors["on_accent"], colors["accent"]),
    }
    return {
        "family": fam_id, "family_label": fam_label,
        "palette_source": source, "palette_name": pal_name, "mode": mode,
        "user_colors": user, "user_color_terms": [] if explicit else parsed["found"],
        "flag": None if explicit else parsed["flag"], "avoided_colors": avoid,
        "moods": moods,
        "contrast": {k: round(pal.contrast(a, b), 2) for k, (a, b) in checks.items()},
        "palette_options": options, "font_options": font_options,
        "direction": chosen["name"], "_directions": dirs,
    }


def _tokens_payload(ds, token_format):
    tokens = build_design_tokens(ds)
    out = {}
    if token_format in ("dtcg", "both"):
        out["dtcg"] = tokens
    if token_format in ("css", "both"):
        out["css"] = format_tokens_css(tokens)
    return out


def handle_design_system(body):
    _reject_unknown(body, DS_FIELDS)
    args = _design_system_args(body)
    token_format = _choice(body, "tokens", TOKEN_FORMATS + ("both",))
    text_format = _choice(body, "format", TEXT_FORMATS, default="json")
    include_preview = _bool(body, "include_preview")
    ds, match, design = _generate(args)
    dirs = design.pop("_directions")
    lang = args.get("page_lang") or detect_lang(args["query"])
    name = args["project_name"]
    directions = []
    for d in dirs:
        item = {k: d[k] for k in ("id", "name", "rationale", "tags", "palette_name", "mode", "colors",
                                  "typography", "layout", "imagery", "shape_tokens", "type_tokens", "spacing_tokens")}
        item["tokens_css"] = tokens_css(d)
        item["tailwind"] = tailwind_theme(d)
        if include_preview:
            item["page_html"] = render_page(d, design["family"], lang, name)
        directions.append(item)
    payload = {"query": args["query"], "match": match, "design": design, "page_lang": lang,
               "directions": directions, "design_system": ds}
    if token_format:
        payload["tokens"] = _tokens_payload(ds, token_format)
    if text_format == "markdown":
        payload["markdown"] = format_markdown(ds)
    if include_preview:
        payload["preview_html"] = directions[args.get("direction_index") or 0]["page_html"]
    return payload


def handle_tokens(body):
    allowed = ("query", "product_type", "brand_colors", "palette", "direction_index", "project_name", "variance", "motion", "density", "format")
    _reject_unknown(body, allowed)
    args = _design_system_args({k: v for k, v in body.items() if k != "format"})
    token_format = _choice(body, "format", TOKEN_FORMATS + ("both",), default="both")
    ds, match, design = _generate(args)
    design.pop("_directions", None)
    return {"query": args["query"], "match": match, "design": {k: design[k] for k in (
        "family", "palette_source", "palette_name", "mode", "user_colors", "contrast")},
        "tokens": _tokens_payload(ds, token_format)}


def handle_search(body):
    _reject_unknown(body, ("query", "domain", "max_results", "rtl"))
    query = _string(body, "query", required=True)
    domain = _choice(body, "domain", DOMAINS)
    max_results = _int(body, "max_results", 1, MAX_RESULTS_LIMIT, default=DEFAULT_RESULTS)
    rtl = body.get("rtl")
    if rtl is True:
        rtl = "all"
    elif rtl is False:
        rtl = None
    elif rtl is not None and rtl not in RTL_LEVELS:
        raise ApiError(400, "invalid_field", f"'rtl' must be true or one of: {', '.join(RTL_LEVELS)}")
    try:
        result = search(query, domain, max_results, rtl=rtl)
    except ValueError as exc:
        raise ApiError(400, "invalid_request", str(exc))
    return {**_results_meta(result), **result}


def handle_stack(body):
    _reject_unknown(body, ("query", "stack", "max_results"))
    query = _string(body, "query", required=True)
    stack = _choice(body, "stack", STACKS)
    if stack is None:
        raise ApiError(400, "missing_field", "'stack' is required")
    max_results = _int(body, "max_results", 1, MAX_RESULTS_LIMIT, default=DEFAULT_RESULTS)
    result = search_stack(query, stack, max_results)
    return {**_results_meta(result), **result}


def handle_meta(_body=None):
    return {
        "api_version": API_VERSION,
        "engine_commit": _engine_commit(),
        "domains": DOMAINS,
        "stacks": STACKS,
        "product_types": PRODUCT_TYPES,
        "brief_languages": ["en", "ro"],
        "families": {k: v["label"] for k, v in pal.FAMILIES.items()},
        "rtl_levels": RTL_LEVELS,
        "token_formats": list(TOKEN_FORMATS) + ["both"],
        "dials": {"variance": [1, 10], "motion": [1, 10], "density": [1, 10]},
        "limits": {"query_chars": MAX_QUERY_CHARS, "max_results": MAX_RESULTS_LIMIT,
                   "body_bytes": MAX_BODY_BYTES},
    }


ROUTES = {
    ("POST", "/design-system"): handle_design_system,
    ("POST", "/tokens"): handle_tokens,
    ("POST", "/search"): handle_search,
    ("POST", "/stack"): handle_stack,
    ("GET", "/meta"): handle_meta,
}
PUBLIC_PATHS = {"/health"}


# ---------------------------------------------------------------- HTTP plumbing

def _normalize_path(path):
    path = "/" + path.strip("/")
    for prefix in ("/api/index", "/api"):
        if path == prefix:
            return "/"
        if path.startswith(prefix + "/"):
            return path[len(prefix):]
    return path


def _authorized(environ):
    keys = _csv_env("UIPRO_API_KEYS")
    if not keys:
        raise ApiError(503, "not_configured", "Service has no API keys configured")
    supplied = environ.get("HTTP_X_API_KEY", "")
    auth = environ.get("HTTP_AUTHORIZATION", "")
    if not supplied and auth.lower().startswith("bearer "):
        supplied = auth[7:].strip()
    if not supplied:
        return False
    supplied_b = supplied.encode()
    matched = False
    for key in keys:  # compare against every key: constant time, no early exit
        matched |= hmac.compare_digest(supplied_b, key.encode())
    return matched


def _cors_headers(environ):
    origin = environ.get("HTTP_ORIGIN")
    allowed = _csv_env("UIPRO_ALLOWED_ORIGINS")
    if not origin or origin not in allowed:
        return []
    return [
        ("Access-Control-Allow-Origin", origin),
        ("Vary", "Origin"),
        ("Access-Control-Allow-Methods", "GET, POST, OPTIONS"),
        ("Access-Control-Allow-Headers", "Content-Type, Authorization, X-API-Key"),
        ("Access-Control-Max-Age", "600"),
    ]


def _read_json(environ):
    ctype = environ.get("CONTENT_TYPE", "")
    if "application/json" not in ctype:
        raise ApiError(415, "unsupported_media_type", "Content-Type must be application/json")
    try:
        length = int(environ.get("CONTENT_LENGTH") or 0)
    except ValueError:
        length = 0
    if length > MAX_BODY_BYTES:
        raise ApiError(413, "payload_too_large", f"Body must be at most {MAX_BODY_BYTES} bytes")
    raw = environ["wsgi.input"].read(min(length, MAX_BODY_BYTES) if length else MAX_BODY_BYTES + 1)
    if len(raw) > MAX_BODY_BYTES:
        raise ApiError(413, "payload_too_large", f"Body must be at most {MAX_BODY_BYTES} bytes")
    try:
        body = json.loads(raw or b"{}")
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise ApiError(400, "invalid_json", "Body is not valid JSON")
    if not isinstance(body, dict):
        raise ApiError(400, "invalid_json", "Body must be a JSON object")
    return body


def app(environ, start_response):
    request_id = environ.get("HTTP_X_VERCEL_ID") or uuid.uuid4().hex[:16]
    started = time.perf_counter()
    method = environ.get("REQUEST_METHOD", "GET").upper()
    path = _normalize_path(environ.get("PATH_INFO", "/"))
    headers = [("Content-Type", "application/json; charset=utf-8"),
               ("Cache-Control", "no-store"),
               ("X-Content-Type-Options", "nosniff"),
               ("X-Request-Id", request_id)] + _cors_headers(environ)

    def respond(status, payload=None):
        elapsed = f"{(time.perf_counter() - started) * 1000:.1f}"
        out = headers + [("Server-Timing", f"app;dur={elapsed}")]
        if payload is None:
            start_response(STATUS_TEXT[status], out)
            return [b""]
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        start_response(STATUS_TEXT[status], out + [("Content-Length", str(len(data)))])
        return [data]

    try:
        if method == "OPTIONS":
            return respond(204)
        if path in PUBLIC_PATHS:
            if method != "GET":
                raise ApiError(405, "method_not_allowed", "Use GET")
            return respond(200, {"status": "ok", "api_version": API_VERSION,
                                 "engine_commit": _engine_commit()})
        known_paths = {p for (_, p) in ROUTES}
        if path not in known_paths:
            raise ApiError(404, "not_found", f"No endpoint at {path}")
        handler = ROUTES.get((method, path))
        if handler is None:
            raise ApiError(405, "method_not_allowed", f"Method {method} not allowed here")
        if not _authorized(environ):
            raise ApiError(401, "unauthorized", "Missing or invalid API key")
        body = _read_json(environ) if method == "POST" else None
        return respond(200, {"request_id": request_id, **handler(body)})
    except ApiError as err:
        return respond(err.status, {"request_id": request_id,
                                    "error": {"code": err.code, "message": err.message}})
    except Exception:  # never leak internals to callers
        print(f"[{request_id}] {method} {path}\n{traceback.format_exc()}", file=sys.stderr)
        return respond(500, {"request_id": request_id,
                             "error": {"code": "internal_error",
                                       "message": "Unexpected error; quote the request_id"}})


if __name__ == "__main__":  # local run: python -m service.app
    from wsgiref.simple_server import make_server
    port = int(os.environ.get("PORT", "8787"))
    print(f"UI/UX Pro Max API on http://127.0.0.1:{port}/api/health")
    make_server("127.0.0.1", port, app).serve_forever()
