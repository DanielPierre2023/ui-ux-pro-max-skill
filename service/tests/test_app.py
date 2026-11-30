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

    # -- product finder (EN/RO) and match reporting
    def test_short_english_brief_is_recognized(self):
        status, _, body = call("POST", "/api/design-system", {"query": "restaurant"})
        self.assertEqual(status, 200, body)
        self.assertEqual(body["match"]["method"], "recognized")
        self.assertEqual(body["match"]["product_type"], "Restaurant/Food Service")
        self.assertEqual(body["design_system"]["category"], "Restaurant/Food Service")

    def test_romanian_brief_is_recognized_with_moods(self):
        status, _, body = call("POST", "/api/design-system",
                               {"query": "pensiune la munte, rustică și caldă"})
        self.assertEqual(status, 200, body)
        self.assertEqual(body["match"]["product_type"], "Hotel/Hospitality")
        self.assertIn("rustic", body["match"]["translated_moods"])
        self.assertIn("warm", body["match"]["translated_moods"])

    def test_diacritics_optional(self):
        a = call("POST", "/api/design-system", {"query": "site de știri"})[2]["match"]["product_type"]
        b = call("POST", "/api/design-system", {"query": "site de stiri"})[2]["match"]["product_type"]
        c = call("POST", "/api/design-system", {"query": "site de ştiri"})[2]["match"]["product_type"]
        self.assertEqual({a, b, c}, {"News/Media Platform"})

    def test_explicit_product_type_wins(self):
        status, _, body = call("POST", "/api/design-system",
                               {"query": "something nice", "product_type": "Dental Practice"})
        self.assertEqual(status, 200, body)
        self.assertEqual(body["match"]["method"], "selected")
        self.assertEqual(body["design_system"]["category"], "Dental Practice")

    def test_unknown_product_type_rejected(self):
        self.assertEqual(call("POST", "/api/design-system", {"query": "a", "product_type": "Nope"})[0], 400)

    def test_generic_fallback_is_reported(self):
        status, _, body = call("POST", "/api/design-system", {"query": "test"})
        self.assertEqual(status, 200, body)
        self.assertEqual(body["match"]["method"], "generic")
        self.assertIsNone(body["match"]["product_type"])

    def test_different_briefs_give_different_designs(self):
        seen = set()
        for q in ("restaurant", "magazin online de haine", "cabinet stomatologic", "fitness gym", "law firm"):
            ds = call("POST", "/api/design-system", {"query": q})[2]["design_system"]
            seen.add((ds["category"], ds["colors"]["primary"], ds["typography"]["heading"]))
        self.assertEqual(len(seen), 5)

    def test_everyday_romanian_words_do_not_false_match(self):
        for q in ("ai ceva pentru mine", "vin mâine", "sigur că da"):
            self.assertEqual(call("POST", "/api/design-system", {"query": q})[2]["match"]["method"] in ("engine", "generic"), True, q)

    def test_meta_lists_product_types(self):
        body = call("GET", "/api/meta")[2]
        self.assertEqual(len(body["product_types"]), 194)
        self.assertEqual(body["brief_languages"], ["en", "ro"])

    def test_tokens_endpoint_reports_match(self):
        body = call("POST", "/api/tokens", {"query": "magazin online de lux", "format": "css"})[2]
        self.assertEqual(body["match"]["product_type"], "E-commerce Luxury")

    def test_recognized_type_is_binding_even_with_mood_words(self):
        # "modern" used to pull the engine's own product search to SaaS
        for q, expected in (("magazin online de haine, modern", "E-commerce"),
                            ("modern restaurant", "Restaurant/Food Service"),
                            ("elegant dental clinic", "Dental Practice")):
            body = call("POST", "/api/design-system", {"query": q})[2]
            self.assertEqual(body["design_system"]["category"], expected, q)

    def test_every_product_type_can_be_selected(self):
        from service.product_finder import PRODUCT_TYPES
        for ptype in PRODUCT_TYPES:
            body = call("POST", "/api/design-system", {"query": "website", "product_type": ptype})[2]
            self.assertEqual(body["design_system"]["category"], ptype)

    def test_engine_search_restored_after_request(self):
        import design_system
        before = design_system.search
        call("POST", "/api/design-system", {"query": "restaurant"})
        self.assertIs(design_system.search, before)

    # -- curated palettes, user colors, flags
    def _ds(self, body):
        status, _, data = call("POST", "/api/design-system", body)
        self.assertEqual(status, 200, data)
        return data

    def test_romanian_flag_in_english_and_romanian(self):
        for q in ("news site with the colors of the Romanian flag", "site de știri în culorile drapelului",
                  "tricolor", "steagul României pentru un ziar"):
            d = self._ds({"query": q})
            c = d["design_system"]["colors"]
            self.assertEqual(d["design"]["palette_source"], "user", q)
            self.assertEqual(d["design"]["flag"], "romania", q)
            self.assertEqual((c["primary"], c["secondary"], c["accent"]), ("#002B7F", "#FCD116", "#CE1126"), q)

    def test_flag_colors_flow_into_tokens_and_preview(self):
        d = self._ds({"query": "Romanian flag colors news", "tokens": "css", "include_preview": True})
        self.assertIn("#002B7F", d["tokens"]["css"].upper())
        self.assertIn("#002B7F", d["preview_html"].upper())

    def test_no_false_flag_from_everyday_words(self):
        for q in ("restaurant românesc tradițional cu culori calde", "eu vreau un site pentru restaurant"):
            self.assertEqual(self._ds({"query": q})["design"]["palette_source"], "curated", q)

    def test_color_names_in_romanian(self):
        d = self._ds({"query": "firmă de avocatură, albastru închis și auriu"})
        c = d["design_system"]["colors"]
        self.assertEqual((c["primary"], c["secondary"]), ("#1E3A8A", "#C9A227"))

    def test_hex_codes_in_brief(self):
        c = self._ds({"query": "shop with #0f766e and #f59e0b"})["design_system"]["colors"]
        self.assertEqual((c["primary"], c["secondary"]), ("#0F766E", "#F59E0B"))

    def test_brand_colors_field_wins_over_brief(self):
        d = self._ds({"query": "pink beauty salon", "brand_colors": ["navy", "#C9A227"]})
        self.assertEqual(d["design_system"]["colors"]["primary"], "#1E3A8A")
        self.assertEqual(d["design"]["user_colors"], ["#1E3A8A", "#C9A227"])

    def test_brand_colors_validation(self):
        self.assertEqual(call("POST", "/api/design-system", {"query": "a", "brand_colors": ["blurple"]})[0], 400)
        self.assertEqual(call("POST", "/api/design-system", {"query": "a", "brand_colors": ["red"] * 4})[0], 400)
        self.assertEqual(call("POST", "/api/design-system", {"query": "a", "brand_colors": 5})[0], 400)

    def test_avoided_color_is_respected(self):
        d = self._ds({"query": "beauty salon, romantic, fără roz"})
        self.assertIn("#EC4899", d["design"]["avoided_colors"])
        self.assertNotEqual(d["design"]["palette_name"], "Rose Quartz")

    def test_curated_palette_per_category(self):
        expect = {"law firm": "legal_professional", "restaurant": "restaurant_food",
                  "kids learning app": "kids_family", "gym": "fitness_sport",
                  "site de știri": "news_editorial", "pensiune la munte": "hospitality_travel"}
        for q, fam in expect.items():
            d = self._ds({"query": q})
            self.assertEqual(d["design"]["family"], fam, q)
            self.assertEqual(d["design"]["palette_source"], "curated", q)
            self.assertGreaterEqual(len(d["design"]["palette_options"]), 3, q)

    def test_mood_words_pick_palette_variant(self):
        light = self._ds({"query": "restaurant"})["design"]
        dark = self._ds({"query": "restaurant, dark and elegant"})["design"]
        self.assertEqual(light["mode"], "light")
        self.assertEqual(dark["mode"], "dark")

    def test_every_product_type_has_a_family(self):
        from service.palettes import PRODUCT_FAMILY, FAMILIES
        from service.product_finder import PRODUCT_TYPES
        for t in PRODUCT_TYPES:
            self.assertIn(PRODUCT_FAMILY.get(t), FAMILIES, t)

    def test_all_curated_palettes_meet_wcag_aa(self):
        from service import palettes as p
        pairs = [("foreground", "background"), ("card_foreground", "card"), ("muted_foreground", "background"),
                 ("muted_foreground", "muted"), ("on_primary", "primary"), ("on_secondary", "secondary"),
                 ("on_accent", "accent"), ("on_cta", "cta")]
        for fam in p.FAMILIES.values():
            for o in fam["palettes"]:
                c = p.build_palette(o["primary"], o["secondary"], o["accent"], o["background"], o["foreground"], o["mode"])
                for a, b in pairs:
                    self.assertGreaterEqual(p.contrast(c[a], c[b]), 4.5, (o["name"], a, b))

    def test_any_user_colors_stay_readable(self):
        from service import palettes as p
        samples = [["#FACC15"], ["#84CC16", "#FFFFFF"], ["#FFFFFF"], ["#111111", "#D4AF37"],
                   ["#38BDF8", "#FDBA74", "#A78BFA"], ["#FF00FF"], ["#7F1D1D", "#FCD116"]]
        for cols in samples:
            for q in ("shop", "shop, dark"):
                c = self._ds({"query": q, "brand_colors": cols})["design_system"]["colors"]
                for a, b in (("foreground", "background"), ("on_primary", "primary"), ("on_accent", "accent"),
                             ("muted_foreground", "background"), ("on_cta", "cta")):
                    self.assertGreaterEqual(p.contrast(c[a], c[b]), 4.5, (cols, q, a))

    def test_single_weight_fonts_request_only_400(self):
        from service.palettes import font_pair
        url = font_pair("Bebas Neue", "Barlow")["google_fonts_url"]
        self.assertIn("Bebas+Neue:wght@400&", url)
        self.assertIn("Barlow:wght@400;500;600;700", url)

    def test_palette_field_selects_exact_curated_palette(self):
        d = self._ds({"query": "restaurant", "palette": "Supper Club"})
        self.assertEqual(d["design"]["palette_name"], "Supper Club")
        self.assertEqual(d["design"]["mode"], "dark")
        self.assertEqual(call("POST", "/api/design-system", {"query": "restaurant", "palette": "Nope"})[0], 400)

    # -- design directions: real variety, real pages
    BRIEFS = ["news site", "online clothing shop", "luxury jewelry", "restaurant", "coffee shop",
              "mountain guesthouse", "dental clinic", "medical clinic", "yoga studio", "beauty salon", "gym",
              "law firm", "bank", "crypto exchange", "real estate agency", "construction company",
              "online courses", "kids learning app", "charity", "church", "saas dashboard", "developer tool",
              "ai chatbot", "security company", "photography portfolio", "creative agency", "music festival",
              "video game", "car dealership", "organic farm"]

    def test_directions_data_is_complete_and_valid(self):
        from service import directions as dmod, palettes as p
        from service.content import CONTENT
        vocab = {"hero": {"fullbleed", "split", "masthead", "statement", "bento", "showcase", "oversized"},
                 "shape": set(dmod.SHAPE), "surface": {"border", "shadow", "tonal", "outline"},
                 "type": set(dmod.TYPE), "density": set(dmod.DENSITY), "nav": {"split", "centered", "minimal", "pill"},
                 "button": {"solid", "outline", "underline"}, "motion": {"none", "subtle", "expressive"}}
        self.assertEqual(set(dmod.DIRECTIONS), set(p.FAMILIES))
        self.assertEqual(set(CONTENT), set(p.FAMILIES))
        for fam, dirs in dmod.DIRECTIONS.items():
            self.assertEqual(len(dirs), 3, fam)
            names = {x["name"] for x in p.FAMILIES[fam]["palettes"]}
            for d in dirs:
                self.assertIn(d["palette"], names, (fam, d["name"]))
                self.assertLess(d["font"], len(p.FAMILIES[fam]["fonts"]))
                for k, allowed in vocab.items():
                    self.assertIn(d[k], allowed, (fam, d["name"], k))

    def test_directions_in_a_family_differ_on_at_least_four_dimensions(self):
        from service.directions import DIRECTIONS, DIMENSIONS
        for fam, dirs in DIRECTIONS.items():
            for i in range(3):
                for j in range(i + 1, 3):
                    diff = sum(dirs[i][k] != dirs[j][k] for k in DIMENSIONS)
                    self.assertGreaterEqual(diff, 4, (fam, dirs[i]["name"], dirs[j]["name"], diff))
                    self.assertNotEqual(dirs[i]["hero"], dirs[j]["hero"], (fam, "hero layouts must differ"))

    def test_thirty_briefs_do_not_look_the_same(self):
        from service.render import layout_fingerprint
        firsts, heroes = set(), set()
        for q in self.BRIEFS:
            d = self._ds({"query": q})
            fam = d["design"]["family"]
            L = d["directions"][0]["layout"]
            firsts.add((fam, L["hero"], L["nav"], L["shape"], L["surface"], L["type"]))
            heroes.add(L["hero"])
            self.assertEqual(len({x["layout"]["hero"] for x in d["directions"]}), 3, q)
        self.assertGreaterEqual(len(firsts), 25)
        self.assertGreaterEqual(len(heroes), 6)

    def test_every_direction_renders_a_real_page(self):
        d = self._ds({"query": "restaurant", "include_preview": True})
        for x in d["directions"]:
            page = x["page_html"]
            self.assertTrue(page.startswith("<!doctype html>"))
            self.assertIn("Casa Olivia", page)
            self.assertIn("Tonight", page)            # category-specific section
            self.assertIn(x["colors"]["primary"], page)
            self.assertIn("fonts.googleapis.com", page)
        self.assertEqual(d["preview_html"], d["directions"][0]["page_html"])
        self.assertEqual(len({x["page_html"] for x in d["directions"]}), 3)

    def test_romanian_brief_gets_romanian_page(self):
        d = self._ds({"query": "firmă de avocatură în Cluj", "include_preview": True})
        self.assertEqual(d["page_lang"], "ro")
        self.assertIn('lang="ro"', d["directions"][0]["page_html"])
        self.assertIn("Solicită o consultație", d["directions"][0]["page_html"])
        en = self._ds({"query": "law firm", "include_preview": True, "page_lang": "en"})
        self.assertIn("Request a consultation", en["directions"][0]["page_html"])

    def test_user_colors_apply_to_all_three_directions(self):
        d = self._ds({"query": "site de știri în culorile drapelului"})
        self.assertEqual({x["colors"]["primary"] for x in d["directions"]}, {"#002B7F"})
        self.assertEqual(len({x["layout"]["hero"] for x in d["directions"]}), 3)

    def test_direction_index_selects_design_system(self):
        d = self._ds({"query": "restaurant", "direction_index": 1})
        self.assertEqual(d["design_system"]["direction"], d["directions"][1]["name"])
        self.assertEqual(d["design_system"]["colors"]["primary"], d["directions"][1]["colors"]["primary"])
        self.assertEqual(call("POST", "/api/design-system", {"query": "a", "direction_index": 3})[0], 400)

    def test_text_direction_field_still_works(self):
        self.assertEqual(call("POST", "/api/design-system", {"query": "news", "direction": "rtl"})[0], 200)

    def test_single_weight_display_fonts_are_not_faux_bold(self):
        from service.directions import directions_for
        from service.render import tokens_css
        for d in directions_for("fitness_sport"):
            css = tokens_css(d)
            if d["typography"]["heading"] in ("Anton", "Bebas Neue"):
                self.assertIn("--heading-weight: 400;", css)
                self.assertNotIn("--heading-tracking: -", css)

    def test_project_name_is_escaped_in_pages(self):
        d = self._ds({"query": "restaurant", "project_name": "<script>alert(1)</script>", "include_preview": True})
        self.assertNotIn("<script>alert(1)</script>", d["directions"][0]["page_html"])
        self.assertIn("&lt;script&gt;", d["directions"][0]["page_html"])

    def test_directions_meet_wcag_aa(self):
        from service import palettes as p
        from service.directions import DIRECTIONS, directions_for
        for fam in DIRECTIONS:
            for d in directions_for(fam):
                c = d["colors"]
                for a, b in (("foreground", "background"), ("on_primary", "primary"), ("muted_foreground", "muted"), ("on_accent", "accent")):
                    self.assertGreaterEqual(p.contrast(c[a], c[b]), 4.5, (fam, d["name"], a))


if __name__ == "__main__":
    unittest.main()
