"""
Product finder: turns an everyday English or Romanian brief into one of the
engine's exact product types, so the design system never silently falls back
to the generic "General" profile.

Why: the upstream engine matches products with a deliberately strict BM25
floor, so short briefs ("restaurant", "online shop") and any non-English text
abstain and produce the same generic design. Naming the exact product type
in the query is a guaranteed match, which is what this module supplies.

Matching rules
- Text is lower-cased and stripped of diacritics, so "știri", "stiri" and
  "ştiri" (cedilla) are the same word.
- A phrase matches on word boundaries. A phrase ending in "*" also matches
  longer words (Romanian inflection: "restaurant*" -> "restaurantul").
- Every matched phrase scores its own length, but each stretch of the brief
  counts once per product (no double counting of overlapping aliases). The
  product with the highest total wins, so specific phrases ("magazin online
  de lux") beat general ones; ties go to the type listed first (specific
  types such as Dental Practice are listed before general ones).
- Romanian mood words are translated to the English terms the engine's style
  data uses, so "elegant si modern" still steers the style.
"""

import csv
import re
import unicodedata
from pathlib import Path

_DATA = Path(__file__).resolve().parent.parent / "src" / "ui-ux-pro-max" / "data" / "products.csv"

with _DATA.open(encoding="utf-8") as fh:
    PRODUCT_TYPES = [row["Product Type"] for row in csv.DictReader(fh) if row.get("Product Type")]
_PRODUCT_SET = set(PRODUCT_TYPES)

# product type -> phrases (English and Romanian, written without diacritics)
ALIASES = {
    "E-commerce Luxury": [
        "luxury shop", "luxury store", "luxury boutique", "luxury fashion", "designer clothing",
        "magazin de lux", "magazin online de lux", "boutique de lux", "haine de lux", "bijuteri*",
        "jewelry", "jewellery",
    ],
    "E-commerce": [
        "online shop", "online store", "webshop", "web shop", "e-shop", "eshop", "ecommerce",
        "e-commerce", "shop", "store", "sell products", "clothing", "fashion", "shoes", "apparel",
        "magazin online", "magazin*", "vanzari online", "vand produse", "haine", "imbracaminte",
        "incaltaminte", "pantofi", "moda",
    ],
    "Restaurant/Food Service": [
        "restaurant*", "bistro", "pizzeria", "pizza", "grill", "steakhouse", "food menu",
        "fast food", "sushi", "taverna", "meniu", "mancare", "rezervare masa", "terasa",
    ],
    "Bakery/Cafe": [
        "bakery", "cafe", "coffee shop", "coffee", "patisserie", "pastry", "brutari*", "cofetari*",
        "patiserie", "cafenea", "cafea", "prajitur*",
    ],
    "Brewery/Winery": [
        "brewery", "winery", "vineyard", "wine", "craft beer", "beer", "crama", "vinarie", "vinuri",
        "podgori*", "bere", "berari*",
    ],
    "Food Delivery / On-Demand": [
        "food delivery", "order food", "livrare mancare", "livrari mancare", "comanda mancare",
    ],
    "Hotel/Hospitality": [
        "hotel*", "resort", "guesthouse", "guest house", "bed and breakfast", "accommodation",
        "pensiun*", "cazare", "vila", "apartament de inchiriat in regim hotelier",
    ],
    "Travel/Tourism Agency": [
        "travel agency", "travel", "tourism", "tours", "trip", "holiday", "vacation",
        "agentie de turism", "agentie de voiaj", "turism", "excursi*", "vacant*", "calatori*",
    ],
    "News/Media Platform": [
        "news", "newspaper", "news site", "news portal", "media", "journalism", "press",
        "stiri", "stire", "ziar", "jurnal*", "presa", "publicatie", "portal de stiri", "actualitate",
    ],
    "Magazine/Blog": [
        "blog", "blogger", "magazine", "editorial", "articles", "revista", "articole",
    ],
    "Dental Practice": [
        "dentist", "dental", "orthodont*", "stomatolog*", "dentar", "cabinet stomatologic",
    ],
    "Pharmacy/Drug Store": ["pharmacy", "drugstore", "farmaci*"],
    "Veterinary Clinic": ["veterinary", "vet clinic", "veterinar*"],
    "Medical Clinic": [
        "clinic", "medical", "doctor", "hospital", "healthcare", "clinic*", "medic*", "spital",
        "cabinet medical", "policlinic*", "sanatate",
    ],
    "Beauty/Spa/Wellness Service": [
        "spa", "beauty salon", "beauty", "salon", "hair salon", "barber", "barbershop", "nails",
        "massage", "wellness", "cosmetic*", "salon de infrumusetare", "frizeri*", "coafor",
        "manichiur*", "masaj", "infrumusetare", "estetic*",
    ],
    "Fitness/Gym App": [
        "gym", "fitness", "personal trainer", "crossfit", "workout", "sala de sport",
        "sala de fitness", "antrenor*", "antrenament*",
    ],
    "Yoga & Stretching Guide": ["yoga", "pilates", "stretching"],
    "Legal Services": [
        "law firm", "lawyer", "attorney", "legal", "notary", "avocat*", "cabinet de avocatura",
        "notar*", "juridic", "consultanta juridica",
    ],
    "Insurance Platform": ["insurance", "asigurar*"],
    "Banking/Traditional Finance": ["bank", "banking", "banca", "bancar*"],
    "Fintech/Crypto": ["fintech", "crypto", "cryptocurrency", "bitcoin", "blockchain", "cripto*"],
    "Real Estate/Property": [
        "real estate", "realtor", "property", "properties", "apartments for sale", "imobiliar*",
        "agentie imobiliara", "apartamente", "case de vanzare", "inchirieri",
    ],
    "Construction/Architecture": [
        "construction", "builder", "contractor", "constructi*", "constructor*", "renovar*",
    ],
    "Architecture / Interior": [
        "architect*", "interior design", "design interior", "amenajari interioare", "arhitect*",
    ],
    "Home Services (Plumber/Electrician)": [
        "plumber", "electrician", "handyman", "cleaning service", "repairs", "instalator*",
        "electrician*", "reparatii", "curatenie", "servicii la domiciliu",
    ],
    "Automotive/Car Dealership": [
        "car dealer", "car dealership", "car repair", "auto service", "garage", "cars",
        "dealer auto", "service auto", "masini", "autoturism*", "piese auto", "vulcanizar*",
    ],
    "Logistics/Delivery": [
        "logistics", "shipping", "courier", "freight", "transport company", "logistic*",
        "curierat", "transport marfa", "expeditii",
    ],
    "Ride Hailing / Transportation": ["taxi", "ride hailing", "transport persoane"],
    "Educational App": ["education", "school", "educati*", "scoala", "liceu", "gradinita"],
    "Online Course/E-learning": [
        "online course", "online courses", "e-learning", "elearning", "course platform",
        "training platform", "academy", "curs online", "cursuri online", "cursuri", "academi*",
        "platforma de cursuri", "instruire", "trainin*",
    ],
    "Kids Learning (ABC & Math)": [
        "kids learning", "children learning", "for kids", "for children", "copii", "pentru copii",
        "invatare copii",
    ],
    "Language Learning App": ["language learning", "learn languages", "limbi straine", "invata limbi"],
    "Childcare/Daycare": ["daycare", "nursery", "childcare", "after school", "cresa", "after-school"],
    "Senior Care/Elderly": ["senior care", "elderly", "nursing home", "camin de batrani", "varstnici"],
    "Non-profit/Charity": [
        "non-profit", "nonprofit", "charity", "ngo", "foundation", "donations", "ong",
        "fundati*", "asociati*", "caritate", "donati*", "voluntar*",
    ],
    "Church/Religious Organization": ["church", "parish", "religious", "biseric*", "parohi*", "manastir*"],
    "Government/Public Service": [
        "government", "city hall", "municipality", "public service", "primari*", "consiliul judetean",
        "institutie publica", "guvern*",
    ],
    "Wedding/Event Planning": [
        "wedding", "event planner", "event planning", "nunt*", "organizare evenimente",
        "planificare evenimente", "botez*",
    ],
    "Event Management": ["conference", "festival", "events", "evenimente", "conferint*"],
    "Photography Studio": ["photographer", "photography", "photo studio", "fotograf*", "studio foto"],
    "Creative Agency": ["creative agency", "design agency", "branding agency", "agentie creativa", "studio de design"],
    "Marketing Agency": ["marketing agency", "digital marketing", "seo agency", "agentie de marketing", "marketing"],
    "Portfolio/Personal": [
        "portfolio", "personal website", "personal site", "resume site", "portofoliu", "site personal",
        "cv online",
    ],
    "B2B Service": [
        "consulting", "consultancy", "b2b", "outsourcing", "call center", "bpo", "consultant*",
        "servicii pentru firme", "externalizare",
        # physical security is a professional B2B service, not a cyber product
        "security company", "security services", "bodyguard*", "close protection", "security guard*",
        "paza", "protectie", "firma de paza", "agenti de securitate", "garda de corp",
    ],
    "Cybersecurity Platform": [
        "cybersecurity", "cyber security", "securitate cibernetica", "securitate it", "pentest*",
    ],
    "SaaS (General)": ["saas", "software", "web app", "platform", "aplicati*", "platforma", "software as a service"],
    "AI/Chatbot Platform": ["ai chatbot", "ai platform", "ai assistant", "ai tool", "chatbot", "artificial intelligence", "inteligenta artificiala", "asistent virtual"],
    "Developer Tool / IDE": ["developer tool", "developer tools", "api", "devtools", "programatori", "dezvoltatori"],
    "Analytics Dashboard": ["dashboard", "analytics", "reporting", "statistici", "raportare", "panou de control"],
    "CRM & Client Management": ["crm", "client management", "customer management", "gestiune clienti"],
    "Job Board/Recruitment": ["job board", "jobs", "recruitment", "hiring", "recrutare", "locuri de munca", "angajari"],
    "Marketplace (P2P)": ["marketplace", "piata online"],
    "Agriculture/Farm Tech": ["farm", "agriculture", "farming", "ferm*", "agricultur*", "agricol*"],
    "Florist/Plant Shop": ["florist", "flower shop", "flowers", "florari*", "flori"],
    "Music Streaming": ["music", "band", "musician", "muzica", "trupa", "muzician*"],
    "Podcast Platform": ["podcast*"],
    "Video Streaming/OTT": ["video streaming", "streaming"],
    "Gaming": ["gaming", "video game", "games", "jocuri", "joc video", "esports"],
    "Sports Team/Club": ["sports club", "football club", "sports team", "club sportiv", "fotbal", "echipa de fotbal"],
    "Museum/Gallery": ["museum", "gallery", "art gallery", "muzeu", "galerie de arta", "galeri*"],
    "Theater/Cinema": ["theater", "theatre", "cinema", "teatru", "cinematograf"],
    "Coworking Space": ["coworking", "co-working", "shared office", "birouri partajate"],
    "Booking & Appointment App": ["booking", "appointments", "programari", "rezervari"],
    "Dating App": ["dating", "matrimonial*", "intalniri"],
    "Pet Tech App": ["pet shop", "pets", "dogs", "cats", "animale de companie", "caini", "pisici"],
    "Mental Health App": ["mental health", "therapy", "psychologist", "psiholog*", "terapie", "sanatate mintala"],
    "Telemedicine Platform": ["telemedicine", "online doctor", "telemedicina", "consultatii online"],
    "Airline": ["airline", "flights", "airport", "zboruri", "aeroport", "companie aeriana"],
    "Sustainable Energy / Climate Tech": [
        "solar", "renewable energy", "green energy", "energie verde", "panouri solare", "energie regenerabila",
    ],
    "Crowdfunding Platform": ["crowdfunding", "fundraising", "strangere de fonduri"],
    "Personal Finance Tracker": ["personal finance", "budget", "buget personal", "finante personale"],
    "Luxury/Premium Brand": ["luxury brand", "premium brand", "lifestyle brand", "brand de lux", "brand premium"],
    "Home Decoration & Interior Design": ["home decor", "decoratiuni", "mobila", "furniture"],
}

# Romanian mood/style words -> English terms used in the engine's style data
MOODS_RO = {
    "elegant*": "elegant", "modern*": "modern", "minimalist*": "minimalist", "minimal": "minimal",
    "luxos": "luxury", "luxoasa": "luxury", "lux": "luxury", "premium": "premium",
    "jucaus*": "playful", "amuzant*": "playful", "distractiv*": "playful", "vesel*": "cheerful",
    "colorat*": "colorful", "vibrant*": "vibrant", "intunecat*": "dark", "dark": "dark",
    "luminos": "bright", "luminoasa": "bright", "serios": "professional", "serioasa": "professional",
    "profesional*": "professional", "corporatist*": "corporate", "prietenos": "friendly",
    "prietenoasa": "friendly", "cald": "warm", "calda": "warm", "natural*": "natural",
    "organic*": "organic", "tehnologic*": "tech", "futurist*": "futuristic", "retro": "retro",
    "vintage": "vintage", "clasic*": "classic", "traditional*": "traditional", "rustic*": "rustic",
    "calm*": "calm", "linistit*": "calm", "energic*": "energetic", "dinamic*": "dynamic",
    "curat*": "clean", "simplu": "simple", "simpla": "simple", "de incredere": "trustworthy",
    "incredere": "trustworthy", "feminin*": "feminine", "masculin*": "bold",
    "indraznet*": "bold", "sofisticat*": "sophisticated", "artistic*": "artistic", "creativ*": "creative",
    "ecologic*": "eco", "verde": "green", "accesibil*": "accessible", "tanar": "youthful",
    "tinereasca": "youthful",
}


def _normalize(text):
    text = unicodedata.normalize("NFKD", text or "")
    text = "".join(ch for ch in text if not unicodedata.combining(ch)).lower()
    return " " + re.sub(r"[^a-z0-9\-]+", " ", text).strip() + " "


def _compile(phrase):
    phrase = phrase.lower()
    stem = phrase.endswith("*")
    core = re.escape(phrase.rstrip("*")).replace(r"\ ", r"\s+")
    return re.compile(r"(?<![a-z0-9])" + core + (r"[a-z0-9]*" if stem else "") + r"(?![a-z0-9])")


_ALIAS_PATTERNS = [(ptype, phrase, _compile(phrase)) for ptype, phrases in ALIASES.items() for phrase in phrases]
_MOOD_PATTERNS = [(_compile(word), english) for word, english in MOODS_RO.items()]

unknown = sorted(set(ALIASES) - _PRODUCT_SET)
if unknown:  # fail loudly at import if upstream renames a product type
    raise RuntimeError(f"product_finder aliases point at unknown product types: {unknown}")


def find_product(query):
    """Return (product_type, matched_phrases) or (None, [])."""
    text = _normalize(query)
    scores, hits, covered = {}, {}, {}
    for ptype, phrase, pattern in _ALIAS_PATTERNS:
        for found in pattern.finditer(text):
            span = set(range(found.start(), found.end()))
            taken = covered.setdefault(ptype, set())
            new = span - taken
            if not new:
                continue
            taken |= span
            scores[ptype] = scores.get(ptype, 0) + len(new)
            label = phrase.rstrip("*")
            if label not in hits.setdefault(ptype, []):
                hits[ptype].append(label)
    if not scores:
        return None, []
    order = {ptype: i for i, ptype in enumerate(ALIASES)}  # tie-break: more specific types are listed first
    best = max(scores, key=lambda p: (scores[p], -order[p]))
    return best, hits[best]


def translate_moods(query):
    text = _normalize(query)
    seen, out = set(), []
    for pattern, english in _MOOD_PATTERNS:
        if english not in seen and pattern.search(text):
            seen.add(english)
            out.append(english)
    return out


# Phrases that name a business the 194 product types lack; they keep the
# closest product type but select a better-fitting design family.
FAMILY_HINTS = {phrase: "security_cyber" for phrase in (
    "security company", "security services", "bodyguard", "close protection", "security guard",
    "paza", "protectie", "firma de paza", "agenti de securitate", "garda de corp")}


def family_hint(matched_terms):
    for t in matched_terms or ():
        if t in FAMILY_HINTS:
            return FAMILY_HINTS[t]
    return None


def resolve(query, product_type=None):
    """Build the query sent to the engine and describe how the product was chosen."""
    moods = translate_moods(query)
    if product_type:
        chosen, method, matched = product_type, "selected", []
    else:
        chosen, matched = find_product(query)
        method = "recognized" if chosen else "engine"
    parts = [chosen] if chosen else []
    parts += moods + [query]
    return " ".join(parts), {"product_type": chosen, "method": method, "matched_terms": matched,
                             "translated_moods": moods, "family_hint": family_hint(matched)}
