"""
Curated palettes and font pairings per category family, plus the color math
that turns 1-3 brand colors into a complete, contrast-checked UI palette.

Why this exists: the upstream engine picks one fixed palette per product row
and some of those are dated or off-brief (pink for a news brief, etc.). This
layer replaces engine colors/fonts with curated, research-backed options and
always lets the user's own colors win.

Research basis (Nov 2026), summarised:
- Industry color conventions: blue for finance/tech/healthcare, red for
  food/retail/entertainment, monochrome for luxury/fashion/automotive; navy +
  gold for legal and finance; teal/green for clinics and wellness; dark +
  single high-energy accent for gyms; earthy greens/clay for agriculture.
- 2026 direction: calm warm-neutral bases (Pantone "Cloud Dancer"), deep
  teal and earth contrasts, tonal palettes, neon only as a micro-accent.
- Typography: serif headlines for editorial/luxury/legal authority, humanist
  or geometric sans for SaaS (Inter/Geist), rounded sans for kids, bold
  condensed display for fitness.
- Accessibility: every text pair here is checked to WCAG 2.2 AA (4.5:1).

All fonts are Google Fonts chosen for Latin Extended coverage (Romanian
ș ț ă î â); FONT_SUBSETS_VERIFIED in the tests documents the check.
"""

import colorsys
import re

# ----------------------------------------------------------------- color math

HEX_RE = re.compile(r"^#?([0-9a-fA-F]{6}|[0-9a-fA-F]{3})$")
WHITE, INK = "#FFFFFF", "#0F172A"


def norm_hex(value):
    m = HEX_RE.match(value.strip())
    if not m:
        raise ValueError(f"not a hex color: {value}")
    h = m.group(1)
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return "#" + h.upper()


def _rgb(h):
    h = norm_hex(h)
    return tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))


def _hex(rgb):
    return "#" + "".join(f"{max(0, min(255, round(c * 255))):02X}" for c in rgb)


def luminance(h):
    def ch(c):
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(c) for c in _rgb(h))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def mix(a, b, t):
    """t=0 -> a, t=1 -> b."""
    ra, rb = _rgb(a), _rgb(b)
    return _hex(tuple(x + (y - x) * t for x, y in zip(ra, rb)))


def hls(h):
    return colorsys.rgb_to_hls(*_rgb(h))


def hue_distance(a, b):
    ha, la, sa = hls(a)
    hb, lb, sb = hls(b)
    grey_a, grey_b = sa < 0.15, sb < 0.15
    if grey_a and grey_b:  # two greys: compare lightness only
        return 1.0 if abs(la - lb) > 0.3 else 0.0
    if grey_a or grey_b:  # a grey never "matches" a real hue
        return 1.0
    d = abs(ha - hb)
    return min(d, 1 - d) * 2  # 0..1


def is_near_white(h):
    return luminance(h) > 0.85


def is_near_black(h):
    return luminance(h) < 0.02


def readable_on(bg, dark=INK, light=WHITE):
    """Best text color for a background (white or ink), always >= 4.5 if possible."""
    return light if contrast(light, bg) >= contrast(dark, bg) else dark


def ensure_contrast(fg, bg, ratio=4.5):
    """Darken or lighten fg toward black/white until it reaches the ratio."""
    if contrast(fg, bg) >= ratio:
        return fg
    target = "#000000" if luminance(bg) > 0.18 else "#FFFFFF"
    for step in range(1, 41):
        cand = mix(fg, target, step / 40)
        if contrast(cand, bg) >= ratio:
            return cand
    return target


def build_palette(primary, secondary=None, accent=None, background=None,
                  foreground=None, mode="light", notes=""):
    """Complete engine-compatible color map from 1-3 brand colors."""
    primary = norm_hex(primary)
    secondary = norm_hex(secondary) if secondary else mix(primary, "#000000" if mode == "light" else "#FFFFFF", 0.25)
    accent = norm_hex(accent) if accent else secondary
    if mode == "dark":
        background = norm_hex(background) if background else mix("#0B0F19", primary, 0.06)
        foreground = norm_hex(foreground) if foreground else mix("#F8FAFC", primary, 0.04)
        card = mix(background, "#FFFFFF", 0.05)
        muted = mix(background, "#FFFFFF", 0.09)
        border = mix(background, "#FFFFFF", 0.16)
    else:
        background = norm_hex(background) if background else mix("#FFFFFF", primary, 0.025)
        foreground = norm_hex(foreground) if foreground else mix("#0B1220", primary, 0.12)
        card = "#FFFFFF" if luminance(background) < 0.97 else mix(background, primary, 0.02)
        muted = mix(background, primary, 0.06)
        border = mix(background, primary, 0.16)
    foreground = ensure_contrast(foreground, background, 7.0)
    muted_fg = ensure_contrast(mix(foreground, background, 0.35), muted, 4.5)
    muted_fg = ensure_contrast(muted_fg, background, 4.5)
    on = {k: ensure_contrast(readable_on(v, dark=INK if mode == "light" else "#0B0F19"), v, 4.5)
          for k, v in (("primary", primary), ("secondary", secondary), ("accent", accent))}
    destructive = "#DC2626" if mode == "light" else "#F87171"
    # CTA: accent when it stands out against the page, else primary
    cta = accent if contrast(accent, background) >= 3.0 else primary
    return {
        "primary": primary, "on_primary": on["primary"],
        "secondary": secondary, "on_secondary": on["secondary"],
        "accent": accent, "on_accent": on["accent"],
        "background": background, "foreground": foreground,
        "card": card, "card_foreground": ensure_contrast(foreground, card, 7.0),
        "muted": muted, "muted_foreground": muted_fg,
        "border": border,
        "destructive": destructive, "on_destructive": readable_on(destructive),
        "ring": primary if contrast(primary, background) >= 3.0 else foreground,
        "notes": notes,
        "cta": cta, "text": foreground, "on_cta": on["accent"] if cta == accent else on["primary"],
    }


# ------------------------------------------------------------- font catalogue
# weights requested from Google Fonts (single-weight families must ask for 400 only)
FONT_WEIGHTS = {
    "Bebas Neue": "400", "Anton": "400", "DM Serif Display": "400", "Instrument Serif": "400",
    "Marcellus": "400", "Prata": "400", "Tenor Sans": "400", "Gloock": "400",
    "Lato": "400;700", "Libre Baskerville": "400;700", "Merriweather": "400;700",
}
SERIF = {"Playfair Display", "Cormorant Garamond", "Libre Baskerville", "Lora", "Merriweather",
         "Newsreader", "Source Serif 4", "Fraunces", "DM Serif Display", "Bodoni Moda", "Cinzel",
         "EB Garamond", "IBM Plex Serif", "Marcellus", "Instrument Serif", "Spectral", "Crimson Pro",
         "Literata", "Prata", "Cormorant", "Gloock"}
MONO = {"JetBrains Mono", "IBM Plex Mono", "Space Mono"}


def font_pair(heading, body, mood=""):
    families = [heading] if heading == body else [heading, body]
    query = "&".join(
        "family=" + f.replace(" ", "+") + ":wght@" + FONT_WEIGHTS.get(f, "400;500;600;700")
        for f in families)
    url = f"https://fonts.googleapis.com/css2?{query}&display=swap"

    def stack(f):
        return "serif" if f in SERIF else ("monospace" if f in MONO else "sans-serif")
    kind = ("Serif" if heading in SERIF else "Sans") + " + " + ("Serif" if body in SERIF else "Sans")
    return {
        "heading": heading, "body": body, "mood": mood, "best_for": "",
        "google_fonts_url": url,
        "css_import": f"@import url('{url}');",
        "tailwind_config": f"fontFamily: {{ display: ['{heading}', '{stack(heading)}'], sans: ['{body}', '{stack(body)}'] }}",
        "category": kind,
    }


# -------------------------------------------------------------- families
# Each palette: name, tags (mood words that select it), mode, primary,
# secondary, accent, optional background/foreground. Fonts: heading, body, tags.

def P(name, tags, primary, secondary, accent, mode="light", bg=None, fg=None):
    return {"name": name, "tags": tags, "mode": mode, "primary": primary, "secondary": secondary,
            "accent": accent, "background": bg, "foreground": fg}


def F(heading, body, tags, mood):
    return {"heading": heading, "body": body, "tags": tags, "mood": mood}


FAMILIES = {
    "news_editorial": {
        "label": "News & editorial",
        "palettes": [
            P("Broadsheet", ["trustworthy", "classic", "serious", "professional"], "#9B1C1C", "#1F2937", "#1D4ED8", bg="#FAFAF7", fg="#111827"),
            P("Ink & Teal", ["modern", "clean", "calm"], "#0F4C5C", "#334155", "#C2410C", bg="#FCFCFA", fg="#0B1320"),
            P("Night Desk", ["dark", "night"], "#F87171", "#94A3B8", "#FBBF24", mode="dark", bg="#0E1116"),
        ],
        "fonts": [
            F("Newsreader", "Source Serif 4", ["classic", "trustworthy", "serious"], "authoritative, readable, editorial"),
            F("Playfair Display", "Source Sans 3", ["elegant", "magazine", "modern"], "magazine headline contrast, clean body"),
            F("Libre Franklin", "Merriweather", ["modern", "bold", "clean"], "modern news headline, comfortable long-read body"),
        ],
    },
    "ecommerce_retail": {
        "label": "Online shop & retail",
        "palettes": [
            P("Clean Commerce", ["modern", "clean", "minimal", "professional"], "#111827", "#374151", "#EA580C", bg="#FFFFFF", fg="#0B0F19"),
            P("Fresh Market", ["friendly", "colorful", "vibrant", "playful"], "#0F766E", "#115E59", "#F59E0B", bg="#FBFAF7"),
            P("Studio Neutral", ["warm", "natural", "elegant", "calm"], "#7C4A2D", "#4B3A2F", "#2F5D50", bg="#F7F3EE", fg="#221A15"),
        ],
        "fonts": [
            F("Plus Jakarta Sans", "Inter", ["modern", "clean", "minimal"], "crisp product UI"),
            F("DM Serif Display", "DM Sans", ["elegant", "warm", "fashion"], "boutique headline, friendly UI"),
            F("Outfit", "Figtree", ["friendly", "playful", "vibrant"], "rounded geometric, approachable"),
        ],
    },
    "luxury_fashion": {
        "label": "Luxury & fashion",
        "palettes": [
            P("Noir & Gold", ["luxury", "premium", "elegant", "dark", "sophisticated"], "#D4AF37", "#E7D8B1", "#B08D57", mode="dark", bg="#111111", fg="#F5F1E8"),
            P("Ivory Atelier", ["minimal", "elegant", "classic", "clean"], "#1A1A1A", "#4A4A4A", "#B08D57", bg="#F9F8F6", fg="#1A1A1A"),
            P("Champagne Navy", ["classic", "trustworthy", "premium"], "#14213D", "#2B3A55", "#C5A047", bg="#FBF9F4", fg="#14213D"),
        ],
        "fonts": [
            F("Cormorant Garamond", "Montserrat", ["luxury", "elegant", "classic"], "high-contrast serif, refined sans"),
            F("Bodoni Moda", "Jost", ["fashion", "bold", "editorial"], "Didone fashion headline"),
            F("Cinzel", "Lato", ["heritage", "classic", "premium"], "engraved capitals, heritage"),
        ],
    },
    "restaurant_food": {
        "label": "Restaurant & food",
        "palettes": [
            P("Trattoria", ["warm", "classic", "rustic", "traditional"], "#B23A2E", "#6B7A3A", "#C9A227", bg="#FFF9F2", fg="#2A1A12"),
            P("Farm Table", ["natural", "organic", "calm", "eco"], "#5C7457", "#3F5140", "#C8693F", bg="#FAF8F2", fg="#22281F"),
            P("Supper Club", ["elegant", "luxury", "dark", "premium"], "#C9A227", "#E9D9A6", "#B23A2E", mode="dark", bg="#141110", fg="#F6EFE4"),
            P("Street Food", ["vibrant", "playful", "colorful", "energetic", "cheerful"], "#E8590C", "#2B9348", "#FACC15", bg="#FFF9EC", fg="#2A1A0F"),
            P("Wine Cellar", ["wine", "sophisticated", "classic", "elegant"], "#7B1E3A", "#4A1426", "#C9A227", bg="#FBF7F4", fg="#2A0F18"),
        ],
        "fonts": [
            F("Playfair Display", "Lato", ["elegant", "classic", "luxury"], "menu-card elegance"),
            F("Fraunces", "Work Sans", ["warm", "rustic", "natural", "organic"], "soft characterful serif, honest body"),
            F("Oswald", "Rubik", ["vibrant", "energetic", "playful", "bold"], "loud street-food signage"),
        ],
    },
    "cafe_bakery": {
        "label": "Café & bakery",
        "palettes": [
            P("Mocha Cream", ["warm", "cozy", "classic", "natural"], "#6F4E37", "#A0785A", "#C2410C", bg="#FBF6EF", fg="#2B1D14"),
            P("Pastry Blush", ["playful", "friendly", "cheerful", "feminine"], "#B4535A", "#7A4E3B", "#5F8A6B", bg="#FFF7F5", fg="#2E1A17"),
            P("Espresso Night", ["dark", "modern", "elegant"], "#D9A066", "#E8C9A0", "#8FB996", mode="dark", bg="#17120F"),
        ],
        "fonts": [
            F("Fraunces", "Nunito Sans", ["warm", "cozy", "playful"], "soft bakery serif"),
            F("DM Serif Display", "Karla", ["classic", "elegant"], "classic café"),
            F("Quicksand", "Nunito", ["friendly", "playful", "cheerful"], "rounded and friendly"),
        ],
    },
    "hospitality_travel": {
        "label": "Hotels & travel",
        "palettes": [
            P("Mountain Lodge", ["rustic", "warm", "natural", "traditional", "calm"], "#4E5B31", "#7A5C3E", "#C26A2E", bg="#F8F5EF", fg="#1F2416"),
            P("Coastal Blue", ["fresh", "modern", "calm", "clean"], "#0B5D7A", "#14919B", "#F2A541", bg="#F7FBFC", fg="#0B2530"),
            P("Grand Hotel", ["luxury", "elegant", "premium", "classic"], "#1E3A5F", "#2E4A6F", "#C5A047", bg="#FAF8F3", fg="#121E2E"),
            P("Night Resort", ["dark", "sophisticated"], "#E0B872", "#9CC5C9", "#E07A5F", mode="dark", bg="#0F1720"),
        ],
        "fonts": [
            F("Cormorant Garamond", "Manrope", ["luxury", "elegant", "classic"], "boutique-hotel serif"),
            F("Fraunces", "Figtree", ["rustic", "warm", "natural"], "warm guesthouse"),
            F("Sora", "Inter", ["modern", "fresh", "clean"], "modern travel booking"),
        ],
    },
    "health_medical": {
        "label": "Health & medical",
        "palettes": [
            P("Clinical Calm", ["calm", "modern", "clean", "trustworthy"], "#0E7C86", "#0B5F67", "#2563EB", bg="#F7FBFB", fg="#0B2125"),
            P("Trust Navy", ["professional", "serious", "classic"], "#1D3A6B", "#2C5490", "#16A34A", bg="#F8FAFC", fg="#0F1B2D"),
            P("Gentle Sage", ["warm", "friendly", "natural", "soft"], "#4F7A5A", "#3D5F46", "#2F6E9E", bg="#F7FAF6", fg="#17231A"),
        ],
        "fonts": [
            F("Plus Jakarta Sans", "Inter", ["modern", "clean"], "clear, calm, accessible"),
            F("Lexend", "Source Sans 3", ["friendly", "accessible", "soft"], "high-legibility humanist"),
            F("Manrope", "Nunito Sans", ["calm", "warm"], "gentle and reassuring"),
        ],
    },
    "dental": {
        "label": "Dental",
        "palettes": [
            P("Fresh Mint", ["fresh", "modern", "clean", "friendly"], "#0F766E", "#0E9F8E", "#0369A1", bg="#F5FBFA", fg="#0A2420"),
            P("Smile Blue", ["professional", "trustworthy", "calm"], "#0B4F8A", "#1E6FB8", "#14B8A6", bg="#F6F9FC", fg="#0B1D33"),
            P("Boutique Dental", ["elegant", "premium", "luxury"], "#1F3B4D", "#3A5A6E", "#B08D57", bg="#FAF9F6", fg="#14232D"),
        ],
        "fonts": [
            F("Manrope", "Inter", ["modern", "clean"], "clean clinical"),
            F("Outfit", "Figtree", ["friendly", "fresh"], "friendly rounded"),
            F("Cormorant Garamond", "Manrope", ["elegant", "premium"], "boutique practice"),
        ],
    },
    "wellness_mind": {
        "label": "Wellness & mindfulness",
        "palettes": [
            P("Sage & Sand", ["calm", "natural", "soft", "organic"], "#5E7D63", "#8A9A7B", "#B5835A", bg="#F8F6F1", fg="#1F2A21"),
            P("Lavender Dusk", ["calm", "feminine", "soft", "dreamy"], "#6D5A96", "#8C7BB5", "#3E8E7E", bg="#F8F6FB", fg="#221B33"),
            P("Deep Rest", ["dark", "night", "calm"], "#9EC5B8", "#B8B3E0", "#E7B07A", mode="dark", bg="#0F1418"),
        ],
        "fonts": [
            F("Fraunces", "Nunito Sans", ["calm", "warm", "organic"], "soft, human"),
            F("Lora", "Lato", ["classic", "calm"], "gentle serif"),
            F("Quicksand", "Nunito", ["soft", "friendly"], "rounded calm"),
        ],
    },
    "beauty_spa": {
        "label": "Beauty & spa",
        "palettes": [
            P("Peach Cream", ["warm", "soft", "feminine", "friendly"], "#B4654A", "#8C5A45", "#5F7F6B", bg="#FFF8F3", fg="#2E1C15"),
            P("Botanical Spa", ["natural", "organic", "calm", "eco"], "#3F6B53", "#5C8A6E", "#B98B5E", bg="#F6F8F3", fg="#18271F"),
            P("Velvet Night", ["luxury", "dark", "elegant", "premium"], "#D6A99A", "#C9B8E6", "#D4AF37", mode="dark", bg="#151214"),
            P("Rose Quartz", ["feminine", "playful", "romantic"], "#B03E6B", "#8A3A5A", "#6B7F5E", bg="#FFF6F9", fg="#2D1220"),
        ],
        "fonts": [
            F("Cormorant Garamond", "Montserrat", ["elegant", "luxury", "feminine"], "refined beauty"),
            F("Marcellus", "Raleway", ["calm", "classic"], "spa serenity"),
            F("Fraunces", "Figtree", ["warm", "natural", "friendly"], "warm and natural"),
        ],
    },
    "fitness_sport": {
        "label": "Fitness & sport",
        "palettes": [
            P("Iron Red", ["bold", "energetic", "dark", "strong"], "#E63946", "#F1F1F1", "#FFB703", mode="dark", bg="#0D0D0D", fg="#F5F5F5"),
            P("Neon Lime", ["modern", "energetic", "dark", "vibrant"], "#B8FF3F", "#E6E6E6", "#FF6B35", mode="dark", bg="#121213", fg="#FDFDFD"),
            P("Studio Light", ["friendly", "clean", "fresh", "calm"], "#1D4ED8", "#0F172A", "#F97316", bg="#F8FAFC", fg="#0B1220"),
        ],
        "fonts": [
            F("Bebas Neue", "Barlow", ["bold", "strong", "energetic"], "condensed impact"),
            F("Anton", "Inter", ["bold", "modern"], "heavy display, neutral UI"),
            F("Archivo", "Archivo", ["clean", "modern", "friendly"], "athletic grotesk"),
        ],
    },
    "legal_professional": {
        "label": "Legal & professional services",
        "palettes": [
            P("Counsel", ["classic", "trustworthy", "serious", "professional", "traditional"], "#14213D", "#2B3A55", "#C5A047", bg="#FAF9F6", fg="#14213D"),
            P("Modern Practice", ["modern", "clean", "friendly"], "#155E75", "#1E3A47", "#C2410C", bg="#F7F9FA", fg="#0F1F26"),
            P("Charcoal & Burgundy", ["bold", "premium", "sophisticated"], "#7A1F2B", "#2E2E2E", "#B08D57", bg="#FAF8F6", fg="#1C1C1C"),
        ],
        "fonts": [
            F("Libre Baskerville", "Source Sans 3", ["classic", "trustworthy", "traditional"], "authoritative serif"),
            F("Playfair Display", "Inter", ["premium", "elegant"], "prestige with clean UI"),
            F("IBM Plex Serif", "IBM Plex Sans", ["modern", "professional"], "precise and modern"),
        ],
    },
    "finance_banking": {
        "label": "Finance & banking",
        "palettes": [
            P("Private Bank", ["classic", "trustworthy", "premium", "serious"], "#0F2A4A", "#1F4E79", "#0E9F6E", bg="#F8FAFC", fg="#0B1A2C"),
            P("Growth Green", ["modern", "fresh", "friendly", "calm"], "#0E7A55", "#0B5E43", "#2563EB", bg="#F6FAF8", fg="#0B1F17"),
            P("Midnight Ledger", ["dark", "modern"], "#60A5FA", "#34D399", "#FBBF24", mode="dark", bg="#0B1120"),
        ],
        "fonts": [
            F("Manrope", "Inter", ["modern", "clean"], "precise fintech-grade UI"),
            F("Source Serif 4", "Source Sans 3", ["classic", "trustworthy"], "established institution"),
            F("IBM Plex Sans", "IBM Plex Sans", ["professional", "serious"], "data-dense clarity"),
        ],
    },
    "fintech_crypto": {
        "label": "Fintech & crypto",
        "palettes": [
            P("Electric Indigo", ["modern", "bold", "vibrant"], "#4F46E5", "#7C3AED", "#10B981", bg="#FAFAFF", fg="#0F0E24"),
            P("Chain Dark", ["dark", "futuristic", "tech"], "#22D3EE", "#A78BFA", "#F59E0B", mode="dark", bg="#0A0B14"),
            P("Trust Teal", ["calm", "trustworthy", "clean"], "#0F766E", "#134E4A", "#6366F1", bg="#F7FBFA"),
        ],
        "fonts": [
            F("Space Grotesk", "Inter", ["futuristic", "tech", "bold"], "technical character"),
            F("Sora", "Inter", ["modern", "clean"], "modern geometric"),
            F("Geist", "Geist", ["minimal", "modern"], "product-grade neutrality"),
        ],
    },
    "real_estate_architecture": {
        "label": "Real estate, construction & interiors",
        "palettes": [
            P("Navy & Brass", ["trustworthy", "classic", "premium", "luxury"], "#1B2A41", "#324A5F", "#B08D57", bg="#FAF9F6", fg="#131D2B"),
            P("Stone & Olive", ["natural", "modern", "calm", "warm"], "#55613F", "#6E6A5E", "#B5651D", bg="#F6F4EF", fg="#1E2117"),
            P("Concrete", ["minimal", "modern", "bold", "industrial"], "#1F2937", "#4B5563", "#F59E0B", bg="#F5F5F4", fg="#111827"),
        ],
        "fonts": [
            F("Playfair Display", "Montserrat", ["luxury", "premium", "classic"], "upscale listings"),
            F("Manrope", "Inter", ["modern", "minimal"], "clean modern"),
            F("Oswald", "Lato", ["bold", "industrial", "strong"], "construction strength"),
        ],
    },
    "education": {
        "label": "Education & learning",
        "palettes": [
            P("Academy Blue", ["trustworthy", "classic", "professional"], "#1E40AF", "#1E3A8A", "#F59E0B", bg="#F8FAFF", fg="#0F172A"),
            P("Growth", ["friendly", "fresh", "modern"], "#0F766E", "#115E59", "#7C3AED", bg="#F7FBFA"),
            P("Scholar", ["classic", "serious", "traditional"], "#7A1F2B", "#3A2E2B", "#B08D57", bg="#FBF8F3", fg="#22191A"),
        ],
        "fonts": [
            F("Lexend", "Source Sans 3", ["friendly", "accessible", "modern"], "reading-friendly"),
            F("Merriweather", "Open Sans", ["classic", "serious"], "academic"),
            F("Plus Jakarta Sans", "Inter", ["modern", "clean"], "modern ed-tech"),
        ],
    },
    "kids_family": {
        "label": "Kids & family",
        "palettes": [
            P("Playground", ["playful", "vibrant", "colorful", "cheerful", "energetic"], "#2563EB", "#DB2777", "#FACC15", bg="#FFFBF0", fg="#1E1B4B"),
            P("Soft Pastel", ["soft", "calm", "friendly"], "#4F7CAC", "#C75F7A", "#7FB77E", bg="#FDFBF7", fg="#1F2937"),
            P("Sunny Days", ["warm", "cheerful", "natural"], "#EA580C", "#0F766E", "#FACC15", bg="#FFF8EE", fg="#2A1607"),
        ],
        "fonts": [
            F("Baloo 2", "Nunito", ["playful", "friendly", "cheerful"], "chunky and friendly"),
            F("Fredoka", "Nunito", ["soft", "playful"], "rounded and soft"),
            F("Lexend", "Lexend", ["accessible", "calm"], "very legible for early readers"),
        ],
    },
    "nonprofit_civic": {
        "label": "Non-profit, civic & faith",
        "palettes": [
            P("Civic Blue", ["trustworthy", "professional", "serious"], "#1E4D8C", "#163A6B", "#E0A526", bg="#F8FAFC", fg="#0E1A2B"),
            P("Hopeful Green", ["warm", "friendly", "natural", "hopeful"], "#2F7D4F", "#1F5C39", "#E07A5F", bg="#F7FAF6", fg="#14251A"),
            P("Heritage", ["classic", "traditional", "calm"], "#6B2D3C", "#3E3A35", "#B08D57", bg="#FBF8F3", fg="#1F1A17"),
        ],
        "fonts": [
            F("Source Serif 4", "Source Sans 3", ["trustworthy", "classic", "serious"], "credible and readable"),
            F("Merriweather", "Lato", ["warm", "traditional"], "warm and traditional"),
            F("Lexend", "Source Sans 3", ["accessible", "friendly", "modern"], "maximum legibility"),
        ],
    },
    "saas_productivity": {
        "label": "SaaS & productivity",
        "palettes": [
            P("Product Blue", ["modern", "clean", "professional", "trustworthy"], "#2563EB", "#1E40AF", "#0EA5E9", bg="#FFFFFF", fg="#0B1220"),
            P("Deep Teal", ["calm", "modern", "fresh"], "#1F5C63", "#164047", "#E9A23B", bg="#F8FAF9", fg="#0E1E20"),
            P("Graphite", ["dark", "minimal", "tech"], "#818CF8", "#22D3EE", "#F472B6", mode="dark", bg="#0B0D12"),
        ],
        "fonts": [
            F("Inter", "Inter", ["modern", "clean", "minimal"], "industry-standard UI"),
            F("Geist", "Geist", ["minimal", "tech", "modern"], "crisp modern product"),
            F("Plus Jakarta Sans", "Inter", ["friendly", "fresh"], "friendlier product voice"),
        ],
    },
    "dev_tools": {
        "label": "Developer tools & deep tech",
        "palettes": [
            P("Terminal", ["dark", "tech", "minimal"], "#22C55E", "#38BDF8", "#F59E0B", mode="dark", bg="#0A0A0A", fg="#EDEDED"),
            P("Docs Light", ["clean", "minimal", "modern"], "#111827", "#2563EB", "#7C3AED", bg="#FFFFFF", fg="#0B0F19"),
            P("Violet Night", ["futuristic", "dark", "bold"], "#A78BFA", "#22D3EE", "#F472B6", mode="dark", bg="#0C0A14"),
        ],
        "fonts": [
            F("Geist", "Geist", ["minimal", "modern"], "developer-native"),
            F("Space Grotesk", "Inter", ["tech", "bold", "futuristic"], "technical edge"),
            F("JetBrains Mono", "Inter", ["tech", "code"], "code-forward"),
        ],
    },
    "ai_platform": {
        "label": "AI products",
        "palettes": [
            P("Iris", ["modern", "futuristic", "vibrant"], "#6D28D9", "#4F46E5", "#14B8A6", bg="#FBFAFF", fg="#140F2A"),
            P("Warm Intelligence", ["warm", "calm", "friendly", "natural"], "#C2410C", "#7C2D12", "#0F766E", bg="#FAF7F2", fg="#1C1410"),
            P("Neural Dark", ["dark", "tech", "futuristic"], "#A78BFA", "#2DD4BF", "#FBBF24", mode="dark", bg="#0B0A12"),
        ],
        "fonts": [
            F("Instrument Serif", "Inter", ["elegant", "premium", "warm"], "editorial AI look"),
            F("Space Grotesk", "Inter", ["tech", "futuristic"], "technical"),
            F("Geist", "Geist", ["minimal", "modern"], "clean product"),
        ],
    },
    "security_cyber": {
        "label": "Security & cyber",
        "palettes": [
            P("Command", ["dark", "serious", "tech", "strong"], "#22C55E", "#60A5FA", "#F59E0B", mode="dark", bg="#0A0F0D"),
            P("Shield Navy", ["trustworthy", "professional", "classic"], "#0F2A4A", "#1D4E89", "#E11D48", bg="#F7F9FC", fg="#0A1626"),
            P("Steel", ["minimal", "modern", "bold"], "#111827", "#374151", "#DC2626", bg="#F5F6F7", fg="#0B0F19"),
        ],
        "fonts": [
            F("Space Grotesk", "Inter", ["tech", "modern"], "technical precision"),
            F("Rajdhani", "Inter", ["bold", "strong"], "tactical"),
            F("IBM Plex Sans", "IBM Plex Sans", ["professional", "serious"], "sober and clear"),
        ],
    },
    "creative_agency": {
        "label": "Creative, agency & portfolio",
        "palettes": [
            P("Gallery White", ["minimal", "elegant", "clean"], "#111111", "#3F3F46", "#E11D48", bg="#FAFAF9", fg="#0A0A0A"),
            P("Bold Studio", ["bold", "vibrant", "playful", "colorful"], "#4338CA", "#DB2777", "#FACC15", bg="#FFFDF7", fg="#111111"),
            P("Darkroom", ["dark", "artistic", "sophisticated"], "#F5F5F4", "#A8A29E", "#F97316", mode="dark", bg="#0C0A09"),
        ],
        "fonts": [
            F("Syne", "Inter", ["bold", "artistic", "creative"], "expressive display"),
            F("Instrument Serif", "Instrument Sans", ["elegant", "minimal"], "gallery editorial"),
            F("Space Grotesk", "DM Sans", ["modern", "clean"], "modern studio"),
        ],
    },
    "media_entertainment": {
        "label": "Music, film & entertainment",
        "palettes": [
            P("Stage Lights", ["dark", "vibrant", "bold", "energetic"], "#F43F5E", "#A78BFA", "#FBBF24", mode="dark", bg="#0B0B10"),
            P("Velvet Curtain", ["classic", "elegant", "luxury"], "#7F1D1D", "#3B0A0A", "#D4AF37", bg="#FBF7F2", fg="#1F0B0B"),
            P("Pop", ["playful", "colorful", "cheerful", "modern"], "#7C3AED", "#EC4899", "#06B6D4", bg="#FFFFFF", fg="#140A26"),
        ],
        "fonts": [
            F("Bebas Neue", "Inter", ["bold", "energetic"], "poster headline"),
            F("Playfair Display", "Lato", ["classic", "elegant"], "theatre programme"),
            F("Unbounded", "Manrope", ["playful", "modern"], "contemporary pop"),
        ],
    },
    "gaming": {
        "label": "Gaming",
        "palettes": [
            P("Arcade Neon", ["dark", "vibrant", "energetic", "futuristic"], "#22D3EE", "#F472B6", "#A3E635", mode="dark", bg="#09090F"),
            P("Quest", ["playful", "colorful", "cheerful"], "#7C3AED", "#F59E0B", "#10B981", bg="#FFFBF5", fg="#1A1033"),
            P("Tactical", ["serious", "dark", "bold"], "#F97316", "#94A3B8", "#EF4444", mode="dark", bg="#0E0F11"),
        ],
        "fonts": [
            F("Chakra Petch", "Exo 2", ["futuristic", "tech", "bold"], "game HUD"),
            F("Baloo 2", "Nunito", ["playful", "cheerful"], "casual and friendly"),
            F("Rajdhani", "Exo 2", ["futuristic", "dark"], "sci-fi HUD"),
        ],
    },
    "automotive_mobility": {
        "label": "Automotive, mobility & logistics",
        "palettes": [
            P("Showroom", ["luxury", "premium", "dark", "sophisticated"], "#E5E7EB", "#9CA3AF", "#DC2626", mode="dark", bg="#0B0C0E"),
            P("Workshop", ["bold", "strong", "industrial", "energetic"], "#C2410C", "#1F2937", "#FACC15", bg="#F7F7F6", fg="#111111"),
            P("Route Blue", ["modern", "clean", "trustworthy", "professional"], "#1D4ED8", "#0F172A", "#F59E0B", bg="#F8FAFC", fg="#0B1220"),
        ],
        "fonts": [
            F("Barlow Condensed", "Barlow", ["bold", "strong", "industrial"], "automotive condensed"),
            F("Sora", "Inter", ["modern", "clean"], "modern mobility"),
            F("Montserrat", "Inter", ["premium", "classic"], "confident dealer"),
        ],
    },
    "eco_agri_energy": {
        "label": "Agriculture, eco & energy",
        "palettes": [
            P("Field & Clay", ["natural", "organic", "warm", "rustic", "traditional"], "#3F6B35", "#6B4F2E", "#C8693F", bg="#F8F5EC", fg="#1D2416"),
            P("Forest", ["calm", "eco", "green", "trustworthy"], "#1B4332", "#2D6A4F", "#E9A23B", bg="#F4F8F4", fg="#0F2219"),
            P("Clean Energy", ["modern", "fresh", "tech", "bright"], "#0E7C66", "#0369A1", "#FACC15", bg="#F6FBF9", fg="#0B1F1A"),
        ],
        "fonts": [
            F("Fraunces", "Work Sans", ["natural", "organic", "warm"], "earthy and honest"),
            F("Manrope", "Inter", ["modern", "tech", "fresh"], "clean-tech"),
            F("Archivo", "Source Sans 3", ["bold", "strong"], "practical"),
        ],
    },
    "events_wedding": {
        "label": "Weddings, events & relationships",
        "palettes": [
            P("Ivory & Sage", ["elegant", "natural", "romantic", "calm"], "#5F7A61", "#8A6F5A", "#B08D57", bg="#FBF9F4", fg="#22261F"),
            P("Blush & Gold", ["romantic", "feminine", "luxury"], "#A8505F", "#7A3E49", "#B08D57", bg="#FFF8F6", fg="#2A1418"),
            P("Gala Night", ["dark", "luxury", "elegant"], "#D4AF37", "#E8C9C9", "#9FB8AD", mode="dark", bg="#111014"),
        ],
        "fonts": [
            F("Cormorant Garamond", "Montserrat", ["elegant", "romantic", "luxury"], "invitation elegance"),
            F("Cormorant", "Lato", ["minimal", "elegant"], "airy and refined"),
            F("Playfair Display", "Raleway", ["classic", "romantic"], "classic celebration"),
        ],
    },
    "social_community": {
        "label": "Social & community",
        "palettes": [
            P("Friendly Blue", ["friendly", "modern", "clean"], "#2563EB", "#7C3AED", "#F59E0B", bg="#FFFFFF", fg="#0B1220"),
            P("Warm Circle", ["warm", "cheerful", "playful"], "#E4572E", "#7A2E8E", "#2A9D8F", bg="#FFF9F4", fg="#231312"),
            P("Late Chat", ["dark", "modern"], "#60A5FA", "#F472B6", "#34D399", mode="dark", bg="#0C0F14"),
        ],
        "fonts": [
            F("Plus Jakarta Sans", "Inter", ["modern", "friendly"], "social and clear"),
            F("Outfit", "Figtree", ["playful", "warm"], "rounded and warm"),
            F("Manrope", "Manrope", ["minimal", "clean"], "quiet and neutral"),
        ],
    },
    "pets": {
        "label": "Pets & veterinary",
        "palettes": [
            P("Happy Paws", ["friendly", "playful", "cheerful", "warm"], "#D9480F", "#0F766E", "#F59E0B", bg="#FFF9F2", fg="#2A1608"),
            P("Vet Care", ["calm", "trustworthy", "clean", "professional"], "#0E7490", "#155E75", "#16A34A", bg="#F6FAFB", fg="#0B2229"),
            P("Meadow", ["natural", "soft", "calm"], "#4D7C5B", "#7A6A4F", "#E07A5F", bg="#F8F8F2", fg="#1C2619"),
        ],
        "fonts": [
            F("Baloo 2", "Nunito", ["playful", "friendly"], "friendly and fun"),
            F("Manrope", "Inter", ["calm", "professional"], "clinic-clean"),
            F("Fraunces", "Nunito Sans", ["warm", "natural"], "warm and caring"),
        ],
    },
    "florist_garden": {
        "label": "Florist & garden",
        "palettes": [
            P("Garden Rose", ["romantic", "feminine", "natural", "soft"], "#A23B5A", "#5C7A52", "#E0A526", bg="#FFF8F7", fg="#2A1219"),
            P("Greenhouse", ["natural", "fresh", "organic", "calm"], "#3E6B48", "#7A8B5A", "#D97757", bg="#F6F9F3", fg="#16241A"),
            P("Dried Bouquet", ["warm", "rustic", "elegant"], "#8C5A3C", "#6E6248", "#7A8B5A", bg="#FAF6EF", fg="#271B12"),
        ],
        "fonts": [
            F("Cormorant Garamond", "Montserrat", ["elegant", "romantic"], "botanical elegance"),
            F("Fraunces", "Work Sans", ["natural", "warm", "rustic"], "garden warmth"),
            F("Marcellus", "Raleway", ["calm", "soft"], "airy floral"),
        ],
    },
}

FONT_WEIGHTS.update({"Rajdhani": "400;500;600;700", "Unbounded": "400;500;600;700",
                     "Barlow Condensed": "400;500;600;700", "Open Sans": "400;500;600;700"})

# ------------------------------------------------------- product -> family
PRODUCT_FAMILY = {
    # news & publishing
    "News/Media Platform": "news_editorial", "Magazine/Blog": "news_editorial",
    "Newsletter Platform": "news_editorial", "Academic Journal / Scholarly Publishing": "news_editorial",
    "Wiki / Encyclopedia": "news_editorial", "Bookmark & Read-Later": "news_editorial",
    "Book & Reading Tracker": "news_editorial", "Changelog / Release Notes": "dev_tools",
    # retail
    "E-commerce": "ecommerce_retail", "Marketplace (P2P)": "ecommerce_retail",
    "Classifieds / Buy-Sell": "ecommerce_retail", "Auction Platform": "ecommerce_retail",
    "Subscription Box Service": "ecommerce_retail", "Digital Products/Downloads": "ecommerce_retail",
    "Grocery & Shopping List": "ecommerce_retail", "Gift & Wishlist": "ecommerce_retail",
    "Hyperlocal Services": "ecommerce_retail", "Directory / Listing Site": "ecommerce_retail",
    "Review Platform": "ecommerce_retail", "Pharmacy/Drug Store": "health_medical",
    "Wardrobe & Outfit Planner": "luxury_fashion",
    "E-commerce Luxury": "luxury_fashion", "Luxury/Premium Brand": "luxury_fashion",
    # food & drink
    "Restaurant/Food Service": "restaurant_food", "Food Delivery / On-Demand": "restaurant_food",
    "Recipe & Cooking App": "restaurant_food", "Brewery/Winery": "restaurant_food",
    "Bakery/Cafe": "cafe_bakery", "Calorie & Nutrition Counter": "wellness_mind",
    # hospitality
    "Hotel/Hospitality": "hospitality_travel", "Travel/Tourism Agency": "hospitality_travel",
    "Airline": "hospitality_travel", "Road Trip Planner": "hospitality_travel",
    "Local Events & Discovery": "media_entertainment", "Coworking Space": "creative_agency",
    # health
    "Healthcare App": "health_medical", "Medical Clinic": "health_medical",
    "Patient Portal / Health Records": "health_medical", "Telemedicine Platform": "health_medical",
    "Senior Care/Elderly": "health_medical", "Medication & Pill Reminder": "health_medical",
    "Biotech / Life Sciences": "health_medical", "Dental Practice": "dental",
    "Veterinary Clinic": "pets", "Pet Tech App": "pets",
    "Mental Health App": "wellness_mind", "Meditation & Mindfulness": "wellness_mind",
    "Yoga & Stretching Guide": "wellness_mind", "Sleep Tracker": "wellness_mind",
    "Mood Tracker": "wellness_mind", "Biohacking / Longevity App": "wellness_mind",
    "White Noise & Ambient Sound": "wellness_mind", "Period & Cycle Tracker": "wellness_mind",
    "Water & Hydration Reminder": "wellness_mind", "Fasting & Intermittent Timer": "wellness_mind",
    "Habit Tracker": "wellness_mind", "Diary & Journal App": "wellness_mind",
    "Beauty/Spa/Wellness Service": "beauty_spa",
    # fitness
    "Fitness/Gym App": "fitness_sport", "Sports Team/Club": "fitness_sport",
    "Running & Cycling GPS": "fitness_sport",
    # professional
    "Legal Services": "legal_professional", "B2B Service": "legal_professional",
    "Insurance Platform": "legal_professional", "CRM & Client Management": "legal_professional",
    "Invoice & Billing Tool": "legal_professional", "E-signature / Document Workflow": "legal_professional",
    "Patent / IP Database": "legal_professional", "Job Board/Recruitment": "legal_professional",
    "Freelancer Platform": "legal_professional", "Resume / CV Builder": "legal_professional",
    "Marketing Agency": "creative_agency",
    # finance
    "Banking/Traditional Finance": "finance_banking", "Financial Dashboard": "finance_banking",
    "Personal Finance Tracker": "finance_banking", "Expense Splitter / Bill Split": "finance_banking",
    "Fintech/Crypto": "fintech_crypto", "NFT/Web3 Platform": "fintech_crypto",
    "Crowdfunding Platform": "nonprofit_civic", "Grant / Funding Portal": "nonprofit_civic",
    # property
    "Real Estate/Property": "real_estate_architecture", "Construction/Architecture": "real_estate_architecture",
    "Architecture / Interior": "real_estate_architecture", "Home Decoration & Interior Design": "real_estate_architecture",
    "Home Services (Plumber/Electrician)": "real_estate_architecture",
    # education
    "Educational App": "education", "Online Course/E-learning": "education",
    "LMS (Learning Management System)": "education", "Language Learning App": "education",
    "Coding Bootcamp": "education", "Flashcard & Study Tool": "education",
    "Study Together / Virtual Coworking": "education", "Micro-Credentials/Badges Platform": "education",
    "Research Lab / University Department": "education", "Coding Challenge & Practice": "education",
    "Music Instrument Learning": "education", "Translator App": "education",
    "Kids Learning (ABC & Math)": "kids_family", "Childcare/Daycare": "kids_family",
    "Parenting & Baby Tracker": "kids_family", "Family Calendar & Chores": "kids_family",
    # civic
    "Non-profit/Charity": "nonprofit_civic", "Church/Religious Organization": "nonprofit_civic",
    "Government/Public Service": "nonprofit_civic", "Government Portal / Civic Services": "nonprofit_civic",
    "Citizen Science Platform": "nonprofit_civic", "Emergency SOS & Safety": "nonprofit_civic",
    "Public Transit Guide": "automotive_mobility",
    # tech
    "Developer Tool / IDE": "dev_tools", "API Developer Portal": "dev_tools",
    "Open Source Project Landing": "dev_tools", "Design System/Component Library": "dev_tools",
    "Quantum Computing Interface": "dev_tools", "Smart Home/IoT Dashboard": "dev_tools",
    "Feature Flag / Config Management": "dev_tools", "Status Page / Incident Management": "dev_tools",
    "AI/Chatbot Platform": "ai_platform", "AI Photo & Avatar Generator": "ai_platform",
    "Spatial Computing OS / App": "ai_platform",
    "Cybersecurity Platform": "security_cyber", "VPN & Privacy Tool": "security_cyber",
    "Password Manager": "security_cyber",
    # creative
    "Creative Agency": "creative_agency", "Portfolio/Personal": "creative_agency",
    "Photography Studio": "creative_agency", "Generative Art Platform": "creative_agency",
    "Drawing & Sketching Canvas": "creative_agency", "Photo Editor & Filters": "creative_agency",
    "Short Video Editor": "creative_agency", "Meme & Sticker Maker": "creative_agency",
    "Wallpaper & Theme App": "creative_agency", "Museum/Gallery": "creative_agency",
    "Link-in-Bio Page Builder": "creative_agency",
    # media
    "Music Streaming": "media_entertainment", "Video Streaming/OTT": "media_entertainment",
    "Podcast Platform": "media_entertainment", "Theater/Cinema": "media_entertainment",
    "Music Creation & Beat Maker": "media_entertainment", "Ticketing / Box Office": "media_entertainment",
    "Event Management": "media_entertainment", "Conference / Symposium Landing Page": "media_entertainment",
    # gaming
    "Gaming": "gaming", "Casual Puzzle Game": "gaming", "Trivia & Quiz Game": "gaming",
    "Card & Board Game": "gaming", "Idle & Clicker Game": "gaming", "Word & Crossword Game": "gaming",
    "Arcade & Retro Game": "gaming",
    # mobility
    "Automotive/Car Dealership": "automotive_mobility", "EV/Charging Ecosystem": "automotive_mobility",
    "Ride Hailing / Transportation": "automotive_mobility", "Parking Finder": "automotive_mobility",
    "Logistics/Delivery": "automotive_mobility", "Autonomous Drone Fleet Manager": "automotive_mobility",
    "Space Tech / Aerospace": "automotive_mobility",
    # eco
    "Agriculture/Farm Tech": "eco_agri_energy", "Sustainable Energy / Climate Tech": "eco_agri_energy",
    "Plant Care Tracker": "florist_garden", "Florist/Plant Shop": "florist_garden",
    "Earth Observation / Satellite Imagery Viewer": "eco_agri_energy", "GIS / Web Map Dashboard": "eco_agri_energy",
    "Weather App": "eco_agri_energy",
    # events & social
    "Wedding/Event Planning": "events_wedding", "Dating App": "events_wedding",
    "Couple & Relationship App": "events_wedding",
    "Social Media App": "social_community", "Chat & Messaging App": "social_community",
    "Creator Economy Platform": "social_community", "Membership/Community": "social_community",
    "Anonymous Community / Confession": "social_community", "Forum / Discussion Board": "social_community",
    "Q&A Community Platform": "social_community", "Testimonial & Social Proof Widget": "social_community",
}
for _t in ("SaaS (General)", "Micro SaaS", "Analytics Dashboard", "Productivity Tool",
           "Remote Work/Collaboration Tool", "Knowledge Base/Documentation", "Notes & Writing App",
           "Inventory & Stock Management", "Booking & Appointment App", "Timer & Pomodoro",
           "Scanner & Document Manager", "Calendar & Scheduling App", "Voice Recorder & Memo",
           "Calculator & Unit Converter", "Alarm & World Clock", "File Manager & Transfer",
           "Email Client", "Digital Signage / Kiosk", "No-code / Low-code Builder",
           "RPA / Automation Dashboard", "Survey / Form Builder"):
    PRODUCT_FAMILY[_t] = "saas_productivity"
DEFAULT_FAMILY = "saas_productivity"  # safety net if upstream adds a new product type


def family_for(product_type):
    return PRODUCT_FAMILY.get(product_type or "", DEFAULT_FAMILY)


def _pick(options, moods, avoid=()):
    """Best option by mood-tag overlap; skip options clashing with avoided colors."""
    def score(i_opt):
        i, opt = i_opt
        s = sum(2 for m in moods if m in opt["tags"])
        if "dark" not in moods and opt.get("mode") == "dark":
            s -= 1  # dark variants only when asked (or clearly matching)
        if avoid and any(hue_distance(opt[k], a) < 0.08 and abs(hls(opt[k])[1] - hls(a)[1]) < 0.35
                         for k in ("primary", "secondary", "accent") if opt.get(k) for a in avoid):
            s -= 10
        return (s, -i)
    return max(enumerate(options), key=score)[1]


def curated(product_type, moods=(), avoid=(), palette_name=None, family=None):
    """Return (family_id, label, colors, palette_name, mode, fonts, palette_options, font_options)."""
    fam_id = family if family in FAMILIES else family_for(product_type)
    fam = FAMILIES[fam_id]
    moods = [m.lower() for m in moods]
    chosen = [p for p in fam["palettes"] if palette_name and p["name"] == palette_name]
    pal = chosen[0] if chosen else _pick(fam["palettes"], moods, avoid)
    fnt = _pick(fam["fonts"], moods)
    colors = build_palette(pal["primary"], pal["secondary"], pal["accent"], pal["background"],
                           pal["foreground"], pal["mode"], notes=f"Curated: {fam['label']} — {pal['name']}")
    fonts = font_pair(fnt["heading"], fnt["body"], fnt["mood"])
    fonts["best_for"] = fam["label"]
    options = [{"name": p["name"], "mode": p["mode"], "tags": p["tags"],
                "colors": build_palette(p["primary"], p["secondary"], p["accent"], p["background"],
                                        p["foreground"], p["mode"])}
               for p in fam["palettes"]]
    font_options = [{"heading": f["heading"], "body": f["body"], "mood": f["mood"]} for f in fam["fonts"]]
    return fam_id, fam["label"], colors, pal["name"], pal["mode"], fonts, options, font_options
