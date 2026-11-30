"""Tests for the design API. Run from the repo root: python -m unittest discover service/tests"""

import io
import json
import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from service.app import MAX_BODY_BYTES, app  # noqa: E402

KEY = "test-key-123"


def call(method, path, body=None, key=KEY, headers=None, raw=None):
    data = raw if raw is not None else (json.dumps(body).encode() if body is not None else b"")
    environ = {
        "REQUEST_METHOD": method,
        "PATH_INFO": path,
        "CONTENT_TYPE": "application/json",
        "CONTENT_LENGTH": str(len(data)),
        "wsgi.input": io.BytesIO(data),
    }
    if key:
        environ["HTTP_X_API_KEY"] = key
    environ.update(headers or {})
    captured = {}

    def start_response(status, response_headers):
        captured["status"] = int(status.split()[0])
        captured["headers"] = dict(response_headers)

    chunks = app(environ, start_response)
    payload = b"".join(chunks)
    return captured["status"], captured["headers"], (json.loads(payload) if payload else None)


class ApiTests(unittest.TestCase):
    def setUp(self):
        os.environ["UIPRO_API_KEYS"] = f"old-key,{KEY}"
        os.environ["UIPRO_ALLOWED_ORIGINS"] = "https://builder.example.com"

    # -- access control
    def test_health_is_public(self):
        status, _, body = call("GET", "/api/health", key=None)
        self.assertEqual(status, 200)
        self.assertEqual(body["status"], "ok")

    def test_missing_key_rejected(self):
        status, _, body = call("POST", "/api/search", {"query": "modal focus"}, key=None)
        self.assertEqual(status, 401)
        self.assertEqual(body["error"]["code"], "unauthorized")

    def test_wrong_key_rejected(self):
        status, _, _ = call("POST", "/api/search", {"query": "modal focus"}, key="nope")
        self.assertEqual(status, 401)

    def test_bearer_and_rotated_key_accepted(self):
        status, _, _ = call("GET", "/api/meta", key=None,
                            headers={"HTTP_AUTHORIZATION": "Bearer old-key"})
        self.assertEqual(status, 200)

    def test_fails_closed_without_keys(self):
        os.environ["UIPRO_API_KEYS"] = ""
        status, _, body = call("GET", "/api/meta")
        self.assertEqual(status, 503)
        self.assertEqual(body["error"]["code"], "not_configured")

    def test_cors_only_for_allowed_origin(self):
        _, ok, _ = call("OPTIONS", "/api/search", headers={"HTTP_ORIGIN": "https://builder.example.com"})
        _, bad, _ = call("OPTIONS", "/api/search", headers={"HTTP_ORIGIN": "https://evil.example"})
        self.assertEqual(ok.get("Access-Control-Allow-Origin"), "https://builder.example.com")
        self.assertNotIn("Access-Control-Allow-Origin", bad)

    # -- validation
    def test_unknown_route_and_method(self):
        self.assertEqual(call("GET", "/api/nope")[0], 404)
        self.assertEqual(call("GET", "/api/search")[0], 405)

    def test_validation_errors(self):
        self.assertEqual(call("POST", "/api/search", {})[0], 400)
        self.assertEqual(call("POST", "/api/search", {"query": "x" * 201})[0], 400)
        self.assertEqual(call("POST", "/api/search", {"query": "a", "domain": "nope"})[0], 400)
        self.assertEqual(call("POST", "/api/search", {"query": "a", "extra": 1})[0], 400)
        self.assertEqual(call("POST", "/api/design-system", {"query": "a", "motion": 11})[0], 400)
        self.assertEqual(call("POST", "/api/design-system", {"query": "a", "variance": True})[0], 400)
        self.assertEqual(call("POST", "/api/stack", {"query": "form"})[0], 400)
        self.assertEqual(call("POST", "/api/search", raw=b"{not json")[0], 400)
        self.assertEqual(call("POST", "/api/search", raw=b"[]")[0], 400)

    def test_body_size_limit(self):
        big = json.dumps({"query": "a", "pad": "x" * MAX_BODY_BYTES}).encode()
        self.assertEqual(call("POST", "/api/search", raw=big)[0], 413)

    def test_content_type_required(self):
        status, _, _ = call("POST", "/api/search", {"query": "a"},
                            headers={"CONTENT_TYPE": "text/plain"})
        self.assertEqual(status, 415)

    # -- behaviour
    def test_meta(self):
        status, _, body = call("GET", "/api/meta")
        self.assertEqual(status, 200)
        self.assertIn("ux", body["domains"])
        self.assertIn("react", body["stacks"])

    def test_design_system_full(self):
        status, headers, body = call("POST", "/api/design-system", {
            "query": "bilingual news publication editorial", "project_name": "Test",
            "motion": 3, "density": 5, "tokens": "both", "format": "markdown",
            "include_preview": True,
        })
        self.assertEqual(status, 200, body)
        ds = body["design_system"]
        for key in ("pattern", "style", "colors", "typography", "anti_patterns"):
            self.assertIn(key, ds)
        self.assertIn(":root", body["tokens"]["css"])
        self.assertIn("color", body["tokens"]["dtcg"])
        self.assertIn("#", body["markdown"])
        self.assertIn("<html", body["preview_html"].lower())
        self.assertIn("X-Request-Id", headers)

    def test_tokens_css_only(self):
        status, _, body = call("POST", "/api/tokens", {"query": "fintech dashboard", "format": "css"})
        self.assertEqual(status, 200, body)
        self.assertEqual(set(body["tokens"]), {"css"})

    def test_search_and_stack(self):
        status, _, body = call("POST", "/api/search",
                               {"query": "error summary validation", "domain": "ux", "max_results": 2})
        self.assertEqual(status, 200, body)
        self.assertTrue(body["found"])
        self.assertLessEqual(body["count"], 2)
        status, _, body = call("POST", "/api/stack", {"query": "image optimization", "stack": "nextjs"})
        self.assertEqual(status, 200, body)
        self.assertEqual(body["stack"], "nextjs")

    def test_rtl_filter(self):
        status, _, body = call("POST", "/api/search", {"query": "dashboard", "domain": "style", "rtl": "full"})
        self.assertEqual(status, 200, body)

    def test_path_variants(self):
        self.assertEqual(call("GET", "/api/index/meta")[0], 200)
        self.assertEqual(call("GET", "/meta")[0], 200)


if __name__ == "__main__":
    unittest.main()
