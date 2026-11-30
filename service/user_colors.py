"""
Reads the colors a user asks for, in English or Romanian, so they always win
over curated or engine palettes.

Understands, in order of appearance in the brief:
- hex codes: #002B7F, #fcd116, #abc
- color names with light/dark variants: "red", "dark blue", "navy",
  "roșu", "albastru închis", "bleumarin", "verde deschis", "bordo"...
- flags: "Romanian flag colors", "culorile drapelului", "tricolor",
  "steagul Germaniei", "Cyprus flag"...
- exclusions: "no pink", "without gold", "fără roz", "nu vreau mov"

Romanian flag values are the official digital equivalents (Pantone 280c /
116c / 186c -> #002B7F / #FCD116 / #CE1126). Other flags use their commonly
published web values.
"""

import re

from service.product_finder import _normalize
from service.palettes import norm_hex

# name -> hex, written without diacritics; multi-word names listed first win
COLOR_NAMES = {
    # blues
    "navy": "#1E3A8A", "navy blue": "#1E3A8A", "dark blue": "#1E3A8A", "bleumarin": "#1E3A8A",
    "albastru inchis": "#1E3A8A", "albastra inchis": "#1E3A8A", "albastru-inchis": "#1E3A8A",
    "light blue": "#38BDF8", "sky blue": "#38BDF8", "baby blue": "#7DD3FC", "bleu": "#38BDF8",
    "albastru deschis": "#38BDF8", "albastru-deschis": "#38BDF8",
    "royal blue": "#1D4ED8", "cobalt": "#1D4ED8", "blue": "#2563EB",
    "albastru": "#2563EB", "albastra": "#2563EB", "albastri": "#2563EB", "albastre": "#2563EB",
    "turquoise": "#14B8A6", "turcoaz": "#14B8A6", "teal": "#0F766E", "petrol": "#0F5560",
    "cyan": "#06B6D4",
    # greens
    "dark green": "#166534", "forest green": "#166534", "verde inchis": "#166534", "verde-inchis": "#166534",
    "light green": "#4ADE80", "verde deschis": "#4ADE80", "verde-deschis": "#4ADE80",
    "olive": "#65741B", "oliv": "#65741B", "mint": "#34D399", "menta": "#34D399",
    "sage": "#84A98C", "salvie": "#84A98C", "emerald": "#059669", "smarald": "#059669",
    "lime": "#84CC16", "green": "#16A34A", "verde": "#16A34A", "verzi": "#16A34A",
    # reds & pinks
    "dark red": "#7F1D1D", "rosu inchis": "#7F1D1D", "burgundy": "#7B1E3A", "bordo": "#7B1E3A",
    "wine": "#7B1E3A", "visiniu": "#7B1E3A", "visinie": "#7B1E3A", "maroon": "#7F1D1D",
    "red": "#DC2626", "rosu": "#DC2626", "rosie": "#DC2626", "rosii": "#DC2626",
    "coral": "#FB7185", "corai": "#FB7185",
    "hot pink": "#DB2777", "pink": "#EC4899", "roz": "#EC4899", "magenta": "#C026D3",
    # yellows, oranges, browns
    "gold": "#C9A227", "golden": "#C9A227", "auriu": "#C9A227", "aurie": "#C9A227", "aurii": "#C9A227",
    "yellow": "#FACC15", "galben": "#FACC15", "galbena": "#FACC15", "galbene": "#FACC15", "galbeni": "#FACC15",
    "orange": "#F97316", "portocaliu": "#F97316", "portocalie": "#F97316", "portocalii": "#F97316",
    "peach": "#FDBA74", "piersica": "#FDBA74", "terracotta": "#C2410C", "teracota": "#C2410C",
    "brown": "#92400E", "maro": "#92400E", "chocolate": "#5B3A29", "ciocolatiu": "#5B3A29",
    "beige": "#E7D8C9", "bej": "#E7D8C9", "cream": "#FAF3E0", "crem": "#FAF3E0", "sand": "#E2CFA5", "nisip": "#E2CFA5",
    # purples
    "purple": "#7C3AED", "mov": "#7C3AED", "violet": "#7C3AED", "violeta": "#7C3AED",
    "lavender": "#A78BFA", "lavanda": "#A78BFA", "lila": "#A78BFA", "plum": "#6B2D5C", "prun": "#6B2D5C",
    # neutrals
    "black": "#111111", "negru": "#111111", "neagra": "#111111", "negre": "#111111", "negri": "#111111",
    "white": "#FFFFFF", "alb": "#FFFFFF", "alba": "#FFFFFF", "albe": "#FFFFFF", "albi": "#FFFFFF",
    "charcoal": "#36454F", "antracit": "#36454F", "anthracite": "#36454F",
    "gray": "#6B7280", "grey": "#6B7280", "gri": "#6B7280", "silver": "#A8A9AD",
    "argintiu": "#A8A9AD", "argintie": "#A8A9AD",
}

FLAGS = {
    "romania": ["#002B7F", "#FCD116", "#CE1126"],
    "moldova": ["#0047B6", "#FFD100", "#D21034"],
    "germany": ["#000000", "#DD0000", "#FFCE00"],
    "cyprus": ["#D57800", "#4E5B31", "#FFFFFF"],
    "greece": ["#0D5EAF", "#FFFFFF"],
    "france": ["#0055A4", "#EF4135", "#FFFFFF"],
    "italy": ["#009246", "#CE2B37", "#FFFFFF"],
    "spain": ["#AA151B", "#F1BF00"],
    "uk": ["#012169", "#C8102E", "#FFFFFF"],
    "usa": ["#0A3161", "#B31942", "#FFFFFF"],
    "eu": ["#003399", "#FFCC00"],
    "ukraine": ["#0057B7", "#FFD700"],
    "hungary": ["#477050", "#CE2939", "#FFFFFF"],
    "netherlands": ["#21468B", "#AE1C28", "#FFFFFF"],
    "bulgaria": ["#00966E", "#D62612", "#FFFFFF"],
    "poland": ["#DC143C", "#FFFFFF"],
    "austria": ["#ED2939", "#FFFFFF"],
}
COUNTRY_WORDS = {
    "romania": ["romania", "romanian", "romaniei", "romanesc", "romanesti", "romaneasca"],
    "moldova": ["moldova", "moldovan", "moldovei", "moldovenesc"],
    "germany": ["germany", "german", "germania", "germaniei", "germane"],
    "cyprus": ["cyprus", "cypriot", "cipru", "ciprului", "cipriot"],
    "greece": ["greece", "greek", "grecia", "greciei"],
    "france": ["france", "french", "franta", "frantei"],
    "italy": ["italy", "italian", "italia", "italiei"],
    "spain": ["spain", "spanish", "spania", "spaniei"],
    "uk": ["uk", "british", "united kingdom", "marea britanie", "angliei", "britanic"],
    "usa": ["usa", "american", "united states", "sua", "americii", "american"],
    "eu": ["european union", "uniunea europeana", "uniunii europene", "european"],
    "ukraine": ["ukraine", "ukrainian", "ucraina", "ucrainei"],
    "hungary": ["hungary", "hungarian", "ungaria", "ungariei"],
    "netherlands": ["netherlands", "dutch", "olanda", "olandei"],
    "bulgaria": ["bulgaria", "bulgarian", "bulgariei"],
    "poland": ["poland", "polish", "polonia", "poloniei"],
    "austria": ["austria", "austrian", "austriei"],
}
FLAG_STRONG = r"(?:flag|flags|steag\w*|drapel\w*|tricolor\w*)"
RO_DEFAULT_FLAG = re.compile(r"(?<![a-z])(tricolor\w*|culorile drapelului|culorile steagului|culori nationale|culorile nationale)(?![a-z])")
NEGATION = re.compile(r"(?<![a-z])(no|not|without|avoid|except|fara|nu|evita|evitati)(\s+[a-z]+)?\s+$")
HEX_IN_TEXT = re.compile(r"#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})(?![0-9a-fA-F])")

_NAME_PATTERNS = sorted(
    ((name, hexv, re.compile(r"(?<![a-z])" + re.escape(name).replace(r"\ ", r"[\s-]+") + r"(?![a-z])"))
     for name, hexv in COLOR_NAMES.items()),
    key=lambda t: -len(t[0]))


def _negated(text, start):
    return bool(NEGATION.search(text[max(0, start - 24):start]))


def parse_colors(query):
    """Return {"colors": [hex...], "avoid": [hex...], "found": [labels...], "flag": name|None}."""
    raw = query or ""
    text = _normalize(raw)
    hits, avoid, taken = [], [], set()

    # 1. flags: a strong flag word near the country, or "colors of <country>"
    flag = None
    for country, words in COUNTRY_WORDS.items():
        for w in words:
            cw = re.escape(w).replace(r"\ ", r"\s+")
            near = (rf"{FLAG_STRONG}[^.;!?]{{0,25}}(?<![a-z]){cw}(?![a-z])"
                    rf"|(?<![a-z]){cw}(?![a-z])[^.;!?]{{0,25}}{FLAG_STRONG}")
            phrase = (rf"colou?rs\s+of\s+(?:the\s+)?{cw}(?![a-z])|(?<![a-z]){cw}\s+(?:national\s+)?colou?rs"
                      rf"|culorile\s+(?:nationale\s+(?:ale\s+)?)?{cw}(?![a-z])")
            m = re.search(near, text) or re.search(phrase, text)
            if m:
                flag = country
                for i, h in enumerate(FLAGS[country]):
                    hits.append((m.start() + i * 0.001, h, f"{country} flag"))
                break
        if flag:
            break
    if not flag:
        m = RO_DEFAULT_FLAG.search(text)
        if m:
            flag = "romania"
            for i, h in enumerate(FLAGS["romania"]):
                hits.append((m.start() + i * 0.001, h, "romania flag"))

    # 2. hex codes (from the raw text)
    for m in HEX_IN_TEXT.finditer(raw):
        hits.append((m.start() / max(len(raw), 1) * len(text), norm_hex(m.group(0)), m.group(0).upper()))

    # 3. color names, longest first, no overlaps
    for name, hexv, pattern in _NAME_PATTERNS:
        for m in pattern.finditer(text):
            span = set(range(m.start(), m.end()))
            if span & taken:
                continue
            taken |= span
            if _negated(text, m.start()):
                avoid.append(hexv)
            else:
                hits.append((m.start(), hexv, name))

    hits.sort(key=lambda t: t[0])
    colors, labels = [], []
    for _, h, label in hits:
        if h not in colors:
            colors.append(h)
            labels.append(label)
    return {"colors": colors, "avoid": avoid, "found": labels, "flag": flag}


def parse_brand_colors(values):
    """brand_colors API field: list of hex codes or color names (EN/RO)."""
    out = []
    for v in values:
        v = str(v).strip()
        if HEX_IN_TEXT.fullmatch(v) or re.fullmatch(r"[0-9a-fA-F]{6}", v):
            out.append(norm_hex(v))
            continue
        key = _normalize(v).strip()
        if key in COLOR_NAMES:
            out.append(COLOR_NAMES[key])
            continue
        raise ValueError(v)
    return out
