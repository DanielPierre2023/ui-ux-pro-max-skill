# UI/UX Pro Max — Design API (Daniel Dobos fork)

Your own copy of [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) (MIT), turned into a JSON web service that a website builder can call.

**What it does:** you send a short brief (e.g. *"bilingual news site, editorial, trustworthy"*). You get back a complete design system: page pattern, visual style, color palette, fonts, effects, things to avoid, design tokens (CSS variables or W3C JSON) and an optional preview page. Other endpoints answer single design questions (a palette, a UX rule, a font pairing) and give code guidance for a stack (React, Next.js, Tailwind, Vue, Flutter, …).

**How it's built:** the upstream engine (`src/ui-ux-pro-max/`) is untouched. The service lives in separate files, so GitHub's **Sync fork** button keeps pulling new upstream data without conflicts:

| File | Purpose |
|---|---|
| `api/index.py` | Vercel entry point (one Python function) |
| `service/app.py` | Routing, API-key auth, CORS, validation, errors |
| `service/tests/test_app.py` | 16 tests |
| `vercel.json` | Function, rewrite and security-header config |
| `.vercelignore` | Keeps upstream tooling out of the deployment |
| `public/index.html` | Small landing page at the root URL |

No dependencies: Python standard library only.

---

## Setup (dashboard only, one time)

1. **Commit** the files in this zip to `main` of `DanielPierre2023/ui-ux-pro-max-skill` with the GitHub web UI (one commit).
2. **Vercel → Add New → Project →** import `DanielPierre2023/ui-ux-pro-max-skill`.
   - Framework Preset: **Other**. Leave the build and output settings empty; `vercel.json` sets them.
3. **Vercel → Project → Settings → Environment Variables** (Production + Preview):
   - `UIPRO_API_KEYS` — one long random key. A password manager can generate one, 40+ characters. Several keys separated by commas allow rotation: add the new one, switch the builder over, then remove the old one.
   - `UIPRO_ALLOWED_ORIGINS` — *optional*, only if a browser page calls the API directly, e.g. `https://builder.yourdomain.com`.
4. **Deploy**, then open `https://<project>.vercel.app/api/health`. It should show `{"status":"ok",...}`.
5. *(Recommended)* **Vercel → Project → Firewall → Rate limiting:** add a rule for `/api/*`, e.g. 60 requests/minute per IP.
6. *(Optional)* Add a custom domain such as `design-api.add-individual-solutions.com`.

Without `UIPRO_API_KEYS` the service **fails closed**: every endpoint except `/api/health` answers `503 not_configured`.

---

## Using it from the website builder

Call it **from your server** (Next.js route handler, Supabase edge function, etc.), never from browser code. A key in browser code is public.

```ts
const res = await fetch("https://<project>.vercel.app/api/design-system", {
  method: "POST",
  headers: {
    "Content-Type": "application/json",
    "X-API-Key": process.env.UIPRO_API_KEY!,
  },
  body: JSON.stringify({
    query: "bilingual news publication editorial trustworthy",
    project_name: "Transilvania Times",
    tokens: "css",
    density: 5,
  }),
});
const { design_system, tokens } = await res.json();
// tokens.css -> drop straight into globals.css; design_system.typography -> font links
```

Authentication: `X-API-Key: <key>` or `Authorization: Bearer <key>`.

---

## API reference

All responses are JSON and include `request_id`. Errors look like `{"request_id": "...", "error": {"code": "...", "message": "..."}}`.

### `GET /api/health` (public)
Liveness check → `{"status":"ok","api_version":"1.0.0","engine_commit":"<git sha>"}`

### `GET /api/meta`
Lists `product_types` (all 194), `brief_languages`, domains, stacks, RTL levels, dial ranges and limits. Builders can use it to fill dropdowns.

### `POST /api/design-system`
| Field | Type | Notes |
|---|---|---|
| `query` | string, **required** | What the business is + 2–3 mood words, **English or Romanian**, max 200 chars |
| `product_type` | string | Exact product type from `GET /api/meta` → `product_types` (194). Forces the match |
| `project_name` | string | Shown in markdown/preview |
| `variance` | 1–10 | 1 = centered/minimal, 10 = bold/asymmetric |
| `motion` | 1–10 | Higher attaches a richer GSAP animation snippet |
| `density` | 1–10 | 1 = spacious marketing, 10 = dense dashboard spacing |
| `tokens` | `css` \| `dtcg` \| `both` | Adds `tokens.css` and/or `tokens.dtcg` |
| `format` | `json` \| `markdown` | `markdown` adds a human-readable `markdown` field |
| `include_preview` | boolean | Adds `preview_html`, a self-contained preview page |
| `lang`, `direction` | string, `ltr`/`rtl` | Preview language and text direction |

Returns `match` and `design_system`.

`match` tells you how the product type was chosen. **Always check it**, because a `generic` result means the brief wasn't understood:

| `match.method` | Meaning |
|---|---|
| `selected` | You passed `product_type` |
| `recognized` | The built-in EN/RO product finder recognised it (`matched_terms` shows which words) |
| `engine` | The engine's own matcher found it |
| `generic` | Nothing matched; the result is the engine's generic default design. Ask the user for a clearer brief or a product type |

`match.translated_moods` lists Romanian mood words translated for the style engine (e.g. *elegant, cald → warm*).

`design_system` has `pattern`, `style`, `colors`, `typography`, `key_effects`, `anti_patterns`, `spacing_scale`, `motion_snippet`, `dials` and the reasoning metadata.

### `POST /api/tokens`
`{query, product_type?, project_name?, variance?, motion?, density?, format?: "css"|"dtcg"|"both"}` → `{"tokens": {...}}`. Default `both`.

### `POST /api/search`
`{query, domain?, max_results? (1–20, default 3), rtl?: true|"full"|"partial"|"caveats"}`
Domains: `style, color, typography, google-fonts, product, landing, ux, icons, chart, gsap, react, web`. Leave `domain` out to auto-detect. Response includes `found` and `count`; **when `found` is false, treat it as "no match", not as an answer.**

### `POST /api/stack`
`{query, stack, max_results?}` — stacks: `react, nextjs, vue, svelte, astro, nuxtjs, nuxt-ui, angular, laravel, html-tailwind, shadcn, threejs, react-native, flutter, swiftui, jetpack-compose, javafx, wpf, winui, avalonia, uno, uwp, pyside6-qss`.

### Limits
Body ≤ 8 KB · `query` ≤ 200 chars · unknown fields are rejected (typos fail loudly) · `Cache-Control: no-store`.

---

## Product finder (English + Romanian)

The engine's own product matcher is strict, so short briefs ("restaurant") and any non-English text used to fall back to one generic design. `service/product_finder.py` fixes that before the engine runs:

- ~70 common business types with English and Romanian phrases. Diacritics are optional (ș = ş = s), and Romanian word endings are handled (`restaurant*` matches *restaurantul*).
- Romanian mood words are translated to the English terms the style data uses.
- If upstream ever renames a product type, the service refuses to start (import-time check) instead of silently mis-matching. Fix the name in `ALIASES`.
- To add a language or a business type, extend `ALIASES` / `MOODS_RO`, then add a test case.

## Keeping it up to date

- **New upstream data/rules:** GitHub → your fork → **Sync fork → Update branch**. The service files never conflict with upstream. Vercel redeploys automatically, and `/api/health` shows the new `engine_commit`.
- **Before syncing a big upstream release**, glance at its notes for changes to `search()`, `search_stack()` or `generate_design_system()`. Those are the only engine functions the service calls.
- **Upstream workflows:** GitHub disables Actions on forks by default. Leave them disabled; they publish upstream's npm/CLI releases and aren't needed here.

## Local testing (optional, for Claude)

```
python -m unittest discover -s service/tests
UIPRO_API_KEYS=dev python -m service.app   # http://127.0.0.1:8787/api/health
```
