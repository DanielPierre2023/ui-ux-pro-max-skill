"""
Design directions: three deliberately different art directions per category
family. A direction fixes every dimension that makes sites look different,
not only colors and fonts:

  hero      fullbleed | split | masthead | statement | bento | showcase | oversized
  shape     sharp (0-2px) | soft (10px) | round (20px) | pill (pill buttons, 24px cards)
  surface   border | shadow | tonal | outline (thick borders + offset shadow)
  type      editorial | display | tight | light | friendly | mono  (case, weight, tracking, scale)
  density   airy | balanced | compact
  nav       split | centered | minimal | pill
  button    solid | outline | underline
  imagery   photo direction for the art buyer/photographer + preview treatment
  motion    none | subtle | expressive

Why: designers reject AI tools mainly for generic, unreliable output. Shape,
type treatment and layout carry brand personality before any word is read;
changing only colors produced near-identical pages. The three directions of a
family are written to differ on at least four of these dimensions (enforced
by tests), and each references a curated palette and font pairing.
"""

from service import palettes as pal

TYPE = {
    "editorial": {"case": "none", "weight": 600, "tracking": "-0.01em", "scale": 1.333, "italic_accent": True},
    "display":   {"case": "uppercase", "weight": 700, "tracking": "0.04em", "scale": 1.5, "italic_accent": False},
    "tight":     {"case": "none", "weight": 700, "tracking": "-0.035em", "scale": 1.414, "italic_accent": False},
    "light":     {"case": "none", "weight": 400, "tracking": "-0.01em", "scale": 1.333, "italic_accent": True},
    "friendly":  {"case": "none", "weight": 700, "tracking": "-0.01em", "scale": 1.25, "italic_accent": False},
    "mono":      {"case": "none", "weight": 500, "tracking": "-0.02em", "scale": 1.25, "italic_accent": False},
}
SHAPE = {
    "sharp": {"card": "2px", "button": "2px", "input": "2px", "image": "0px"},
    "soft":  {"card": "10px", "button": "8px", "input": "8px", "image": "10px"},
    "round": {"card": "20px", "button": "14px", "input": "12px", "image": "20px"},
    "pill":  {"card": "24px", "button": "999px", "input": "999px", "image": "28px"},
}
DENSITY = {"airy": {"section": "112px", "gap": "32px"},
           "balanced": {"section": "80px", "gap": "24px"},
           "compact": {"section": "56px", "gap": "16px"}}


def D(name, palette, font, hero, shape, surface, type_, density, nav, button, imagery, motion, tags, why):
    return {"name": name, "palette": palette, "font": font, "hero": hero, "shape": shape,
            "surface": surface, "type": type_, "density": density, "nav": nav, "button": button,
            "imagery": imagery, "motion": motion, "tags": tags, "rationale": why}


DIRECTIONS = {
    "news_editorial": [
        D("Broadsheet Authority", "Broadsheet", 0, "masthead", "sharp", "border", "editorial", "compact", "centered", "underline",
          "documentary news photography, natural light, no stock smiles", "none", ["classic", "trustworthy", "serious"],
          "Newspaper masthead, hairline rules and dense columns signal a serious newsroom; readers scan many stories fast."),
        D("Modern Digital Desk", "Ink & Teal", 2, "bento", "soft", "tonal", "tight", "balanced", "split", "solid",
          "bold cropped photos with color overlays for topic sections", "subtle", ["modern", "clean"],
          "Bento grid gives each topic a tile; tight sans headlines feel current and mobile-first."),
        D("Long-read Magazine", "Night Desk", 1, "fullbleed", "round", "shadow", "light", "airy", "minimal", "outline",
          "cinematic full-bleed features, moody portraits", "expressive", ["elegant", "magazine", "dark"],
          "Immersive feature-story treatment for in-depth journalism and opinion."),
    ],
    "ecommerce_retail": [
        D("Clean Catalogue", "Clean Commerce", 0, "showcase", "soft", "border", "tight", "compact", "split", "solid",
          "white-background product shots, consistent angles", "subtle", ["modern", "clean", "minimal"],
          "Product-first grid and fast scanning; mirrors high-converting marketplace patterns."),
        D("Market Bento", "Fresh Market", 2, "bento", "round", "tonal", "friendly", "balanced", "pill", "solid",
          "lifestyle product photos in colorful set-ups", "expressive", ["friendly", "playful", "vibrant"],
          "Category tiles and promotions in a bento layout; friendly and browsable."),
        D("Boutique Lookbook", "Studio Neutral", 1, "split", "sharp", "border", "editorial", "airy", "centered", "underline",
          "editorial lookbook photography on warm neutral sets", "subtle", ["elegant", "warm", "fashion"],
          "Lookbook-style storytelling for a curated, premium shop."),
    ],
    "luxury_fashion": [
        D("Maison Noir", "Noir & Gold", 0, "fullbleed", "sharp", "border", "display", "airy", "centered", "underline",
          "high-contrast campaign photography, deep shadows", "subtle", ["luxury", "dark", "premium"],
          "One focal point per screen, generous space and spaced capitals: classic luxury restraint."),
        D("Atelier Editorial", "Ivory Atelier", 1, "oversized", "sharp", "tonal", "light", "airy", "minimal", "underline",
          "fashion editorial on ivory, lots of negative space", "expressive", ["fashion", "minimal", "editorial"],
          "Oversized Didone headline as the hero, magazine-like asymmetry."),
        D("Heritage House", "Champagne Navy", 2, "split", "soft", "border", "display", "balanced", "split", "outline",
          "craftsmanship close-ups, materials and hands", "none", ["heritage", "classic", "trustworthy"],
          "Heritage storytelling with engraved capitals for established brands."),
    ],
    "restaurant_food": [
        D("Trattoria Table", "Trattoria", 1, "split", "soft", "tonal", "editorial", "balanced", "split", "solid",
          "warm overhead food shots on wood and linen", "subtle", ["warm", "rustic", "classic", "traditional"],
          "Warm, appetising split hero with menu highlights and an obvious reservation button."),
        D("Fine Dining Night", "Supper Club", 0, "fullbleed", "sharp", "border", "light", "airy", "centered", "underline",
          "low-light plated dishes, candlelight, dark backgrounds", "subtle", ["elegant", "luxury", "dark", "premium"],
          "Cinematic dark hero and restrained typography set a high price point before the menu is read."),
        D("Street Food Bold", "Street Food", 2, "bento", "pill", "outline", "display", "compact", "pill", "solid",
          "bright flash photography, hands holding food, motion", "expressive", ["vibrant", "playful", "energetic", "bold"],
          "Loud condensed type, thick outlines and pill buttons: fast, fun, order-now energy."),
    ],
    "cafe_bakery": [
        D("Morning Bakery", "Mocha Cream", 0, "split", "round", "tonal", "editorial", "balanced", "split", "solid",
          "flour, crumbs and morning window light", "subtle", ["warm", "cozy", "classic"],
          "Cozy split hero with today's bakes and opening hours up front."),
        D("Pastry Studio", "Pastry Blush", 2, "bento", "pill", "shadow", "friendly", "balanced", "pill", "solid",
          "pastel close-ups of pastries, playful props", "expressive", ["playful", "friendly", "cheerful"],
          "Rounded, playful tiles for a cake and pastry shop with online orders."),
        D("Specialty Roastery", "Espresso Night", 1, "oversized", "sharp", "border", "light", "airy", "minimal", "underline",
          "dark moody coffee, steam, origin landscapes", "subtle", ["dark", "modern", "elegant"],
          "Third-wave coffee aesthetic: big type, dark tones, origin storytelling."),
    ],
    "hospitality_travel": [
        D("Mountain Retreat", "Mountain Lodge", 1, "fullbleed", "soft", "tonal", "editorial", "airy", "split", "solid",
          "wide landscape shots, cabins at golden hour, guests outdoors", "subtle", ["rustic", "warm", "natural"],
          "Landscape-led hero sells the place; booking bar stays visible."),
        D("Grand Hotel", "Grand Hotel", 0, "split", "sharp", "border", "display", "balanced", "centered", "outline",
          "architectural interiors, symmetry, uniformed service details", "none", ["luxury", "elegant", "classic"],
          "Symmetrical, refined composition with spaced capitals for upscale hotels."),
        D("Coastal Escape", "Coastal Blue", 2, "bento", "round", "shadow", "tight", "balanced", "pill", "solid",
          "bright beach and pool photos, aerial shots", "expressive", ["fresh", "modern", "calm"],
          "Experience tiles (rooms, beach, dining, offers) in a bright bento grid."),
    ],
    "health_medical": [
        D("Calm Clinic", "Clinical Calm", 0, "split", "round", "shadow", "friendly", "balanced", "split", "solid",
          "real doctors and patients, bright clean rooms, no stock smiles", "subtle", ["calm", "modern", "clean"],
          "Reassuring split hero with booking, specialties and trust signals immediately visible."),
        D("Hospital Authority", "Trust Navy", 2, "statement", "soft", "border", "tight", "compact", "split", "solid",
          "facility and team photography, accreditation badges", "none", ["professional", "serious", "trustworthy"],
          "Information-dense layout for larger providers: departments, doctors, insurance."),
        D("Gentle Care", "Gentle Sage", 1, "fullbleed", "pill", "tonal", "light", "airy", "minimal", "outline",
          "soft natural light, plants, human moments", "subtle", ["warm", "friendly", "soft"],
          "Softer, human approach for family medicine, therapy and senior care."),
    ],
    "dental": [
        D("Fresh Smile", "Fresh Mint", 1, "split", "pill", "shadow", "friendly", "balanced", "pill", "solid",
          "bright smiles, modern treatment rooms", "subtle", ["fresh", "friendly", "modern"],
          "Friendly and bright; booking pill always in reach."),
        D("Clinical Precision", "Smile Blue", 0, "statement", "soft", "border", "tight", "compact", "split", "solid",
          "equipment details, before/after cases", "none", ["professional", "trustworthy"],
          "Precise, trustworthy layout with treatments, prices and certifications."),
        D("Boutique Dentistry", "Boutique Dental", 2, "fullbleed", "sharp", "tonal", "light", "airy", "centered", "underline",
          "hotel-like interiors, calm portraits", "subtle", ["elegant", "premium", "luxury"],
          "Spa-like premium practice for cosmetic dentistry."),
    ],
    "wellness_mind": [
        D("Sage Sanctuary", "Sage & Sand", 0, "fullbleed", "round", "tonal", "light", "airy", "minimal", "outline",
          "nature, soft light, slow moments", "subtle", ["calm", "natural", "organic"],
          "Slow, spacious layout that lowers the visitor's pulse."),
        D("Dusk Practice", "Lavender Dusk", 2, "split", "pill", "shadow", "friendly", "balanced", "pill", "solid",
          "dreamy gradients, gentle portraits", "expressive", ["soft", "feminine", "dreamy"],
          "Gentle, rounded app-like look for meditation and mental-health apps."),
        D("Night Ritual", "Deep Rest", 1, "statement", "soft", "border", "editorial", "balanced", "centered", "underline",
          "night sky, dim interiors, candlelight", "subtle", ["dark", "night", "calm"],
          "Dark, calm statement layout for sleep and evening routines."),
    ],
    "beauty_spa": [
        D("Peach Salon", "Peach Cream", 2, "split", "round", "tonal", "editorial", "balanced", "split", "solid",
          "warm skin tones, treatment close-ups", "subtle", ["warm", "friendly", "natural"],
          "Warm split hero with treatments, prices and booking."),
        D("Botanical Spa", "Botanical Spa", 1, "fullbleed", "soft", "border", "light", "airy", "centered", "underline",
          "plants, stone, water, natural textures", "subtle", ["calm", "natural", "organic"],
          "Serene, airy spa layout with rituals and packages."),
        D("Velvet Lounge", "Velvet Night", 0, "oversized", "sharp", "border", "display", "balanced", "minimal", "outline",
          "dark glamour, gold accents, editorial beauty", "expressive", ["luxury", "dark", "elegant"],
          "High-end beauty lounge with oversized elegant type."),
    ],
    "fitness_sport": [
        D("Iron Gym", "Iron Red", 0, "fullbleed", "sharp", "outline", "display", "compact", "split", "solid",
          "gritty training photos, sweat, chalk, motion blur", "expressive", ["bold", "strong", "energetic"],
          "Dark background with one high-energy accent and condensed capitals: performance gym energy."),
        D("Neon Performance", "Neon Lime", 1, "bento", "soft", "tonal", "tight", "balanced", "pill", "solid",
          "athletes mid-movement, neon rim light", "expressive", ["modern", "vibrant", "dark"],
          "Bento of classes, coaches, app and pricing for a modern performance brand."),
        D("Community Studio", "Studio Light", 2, "split", "round", "shadow", "friendly", "airy", "split", "outline",
          "diverse members, bright studio, smiles", "subtle", ["friendly", "clean", "fresh"],
          "Welcoming, inclusive layout for community gyms and studios."),
    ],
    "legal_professional": [
        D("Counsel", "Counsel", 0, "split", "sharp", "border", "editorial", "balanced", "split", "solid",
          "partner portraits, architecture, documents; no gavels", "none", ["classic", "trustworthy", "traditional"],
          "Navy and gold, serif headlines, practice areas, case results and a short consultation form."),
        D("Modern Advisory", "Modern Practice", 2, "statement", "soft", "tonal", "tight", "airy", "minimal", "solid",
          "candid team at work, modern offices", "subtle", ["modern", "friendly"],
          "Plain-language, modern firm: big promise, clear steps, transparent fees."),
        D("Prestige Chambers", "Charcoal & Burgundy", 1, "fullbleed", "sharp", "outline", "display", "compact", "centered", "underline",
          "black-and-white portraits, heritage buildings", "none", ["premium", "sophisticated", "bold"],
          "Prestige, high-stakes practice with strong capitals and dense credentials."),
    ],
    "finance_banking": [
        D("Private Banking", "Private Bank", 1, "split", "sharp", "border", "editorial", "airy", "split", "outline",
          "calm portraits, architecture, quiet luxury", "none", ["classic", "trustworthy", "premium"],
          "Quiet confidence for wealth management and private banking."),
        D("Everyday Money", "Growth Green", 0, "showcase", "round", "shadow", "friendly", "balanced", "pill", "solid",
          "phone app screens, real customers", "subtle", ["modern", "friendly", "fresh"],
          "App-first, friendly banking with the product UI as hero."),
        D("Data Ledger", "Midnight Ledger", 2, "bento", "soft", "tonal", "mono", "compact", "split", "solid",
          "charts and dashboards as imagery", "subtle", ["dark", "modern"],
          "Dense, data-forward layout for investing and financial dashboards."),
    ],
    "fintech_crypto": [
        D("Indigo Launch", "Electric Indigo", 1, "showcase", "round", "shadow", "tight", "balanced", "pill", "solid",
          "3D product renders, app screens, glow", "expressive", ["modern", "bold", "vibrant"],
          "Product-led hero with app mockup and bold indigo energy."),
        D("Chain Terminal", "Chain Dark", 0, "bento", "sharp", "outline", "mono", "compact", "split", "outline",
          "abstract networks, live charts", "expressive", ["dark", "futuristic", "tech"],
          "Terminal-inspired bento with live data tiles for crypto-native audiences."),
        D("Trusted Fintech", "Trust Teal", 2, "split", "soft", "border", "friendly", "airy", "split", "solid",
          "real people using the product, security cues", "subtle", ["calm", "trustworthy", "clean"],
          "Calmer, regulation-friendly fintech that leads with trust and security."),
    ],
    "real_estate_architecture": [
        D("Prime Listings", "Navy & Brass", 0, "fullbleed", "sharp", "border", "display", "balanced", "split", "solid",
          "golden-hour exteriors, wide interiors, drone shots", "subtle", ["luxury", "premium", "classic"],
          "Property-led hero with search bar and featured listings."),
        D("Architect Studio", "Stone & Olive", 1, "oversized", "sharp", "tonal", "light", "airy", "minimal", "underline",
          "architectural photography, materials, shadows", "subtle", ["modern", "minimal", "natural"],
          "Portfolio-first layout where projects and space do the talking."),
        D("Build & Renovate", "Concrete", 2, "split", "soft", "outline", "display", "compact", "split", "solid",
          "sites, crews, before/after, machinery", "none", ["bold", "industrial", "strong"],
          "Robust contractor look: services, process, guarantees and quote form."),
    ],
    "education": [
        D("Academy", "Academy Blue", 0, "split", "soft", "border", "friendly", "balanced", "split", "solid",
          "students learning, instructors, real classrooms", "subtle", ["trustworthy", "professional"],
          "Course catalogue, outcomes and enrolment CTA in a clear, trustworthy layout."),
        D("Learning Playground", "Growth", 2, "bento", "pill", "tonal", "tight", "balanced", "pill", "solid",
          "illustrations and product screens", "expressive", ["friendly", "modern", "fresh"],
          "Modern ed-tech bento with progress, streaks and course tiles."),
        D("Scholarly", "Scholar", 1, "masthead", "sharp", "border", "editorial", "compact", "centered", "underline",
          "campus, libraries, research", "none", ["classic", "serious", "traditional"],
          "Academic, editorial layout for universities and research programmes."),
    ],
    "kids_family": [
        D("Playground", "Playground", 0, "bento", "pill", "outline", "friendly", "balanced", "pill", "solid",
          "bright illustrations, characters, toys", "expressive", ["playful", "vibrant", "cheerful"],
          "Chunky shapes and thick outlines make every tile feel tappable for kids and parents."),
        D("Gentle Pastel", "Soft Pastel", 1, "split", "round", "shadow", "friendly", "airy", "split", "outline",
          "soft family photography, pastel props", "subtle", ["soft", "calm", "friendly"],
          "Calm pastel look that reassures parents (daycare, parenting apps)."),
        D("Sunny Days", "Sunny Days", 2, "fullbleed", "soft", "tonal", "display", "balanced", "centered", "solid",
          "outdoor play, sunshine, real kids having fun", "expressive", ["warm", "cheerful", "natural"],
          "Energetic outdoor feel for camps, clubs and activities."),
    ],
    "nonprofit_civic": [
        D("Civic Service", "Civic Blue", 2, "statement", "soft", "border", "tight", "compact", "split", "solid",
          "real people in the community, public spaces", "none", ["trustworthy", "professional", "accessible"],
          "Task-first, accessible layout for public services: find, apply, contact."),
        D("Hopeful Cause", "Hopeful Green", 0, "fullbleed", "round", "tonal", "editorial", "airy", "minimal", "solid",
          "documentary photos of impact, faces, places", "subtle", ["warm", "hopeful", "friendly"],
          "Story-led cause page: impact numbers, stories and a clear donate button."),
        D("Heritage Community", "Heritage", 1, "split", "sharp", "border", "display", "balanced", "centered", "underline",
          "historic buildings, gatherings, ceremonies", "none", ["classic", "traditional", "calm"],
          "Dignified, traditional look for churches, foundations and heritage groups."),
    ],
    "saas_productivity": [
        D("Product Clarity", "Product Blue", 0, "showcase", "soft", "border", "tight", "balanced", "split", "solid",
          "product UI screenshots, real data", "subtle", ["modern", "clean", "professional"],
          "Product UI as hero, crisp features, social proof and pricing: the proven SaaS flow."),
        D("Bento Platform", "Deep Teal", 2, "bento", "round", "tonal", "friendly", "balanced", "pill", "solid",
          "UI fragments and illustrations in tiles", "expressive", ["fresh", "friendly", "calm"],
          "Feature bento that shows many capabilities at a glance."),
        D("Dark Graphite", "Graphite", 1, "oversized", "sharp", "outline", "mono", "compact", "minimal", "outline",
          "glowing UI on dark, code snippets", "expressive", ["dark", "minimal", "tech"],
          "Oversized type and dark surfaces for a technical, premium product."),
    ],
    "dev_tools": [
        D("Terminal Native", "Terminal", 2, "statement", "sharp", "outline", "mono", "compact", "minimal", "outline",
          "code, terminals, diagrams", "subtle", ["dark", "tech", "code"],
          "Code-forward, terminal-native look developers trust."),
        D("Docs First", "Docs Light", 0, "split", "soft", "border", "tight", "balanced", "split", "solid",
          "API snippets and architecture diagrams", "none", ["clean", "minimal", "modern"],
          "Clean docs-like layout with quickstart and code samples front and centre."),
        D("Violet Launch", "Violet Night", 1, "bento", "round", "shadow", "tight", "balanced", "pill", "solid",
          "glowing abstract renders, UI tiles", "expressive", ["futuristic", "bold", "dark"],
          "Launch-page energy with feature bento and glowing accents."),
    ],
    "ai_platform": [
        D("Editorial AI", "Warm Intelligence", 0, "oversized", "soft", "tonal", "light", "airy", "minimal", "solid",
          "warm human scenes, paper textures", "subtle", ["warm", "elegant", "calm"],
          "Warm, human editorial AI brand with an elegant serif headline."),
        D("Iris Product", "Iris", 1, "showcase", "round", "shadow", "tight", "balanced", "pill", "solid",
          "chat UI, generated outputs, gradients", "expressive", ["modern", "vibrant", "futuristic"],
          "Product demo as hero: prompt box and output preview."),
        D("Neural Dark", "Neural Dark", 2, "bento", "sharp", "outline", "mono", "compact", "split", "outline",
          "abstract neural visuals, benchmarks", "expressive", ["dark", "tech"],
          "Technical, benchmark-led bento for developer-facing AI."),
    ],
    "security_cyber": [
        D("Command Center", "Command", 0, "bento", "sharp", "outline", "mono", "compact", "split", "solid",
          "threat maps, dashboards, night operations", "subtle", ["dark", "tech", "serious"],
          "Ops-room bento: threats, coverage, response times."),
        D("Shield Trust", "Shield Navy", 2, "split", "soft", "border", "tight", "balanced", "split", "solid",
          "professional team, certifications, secure facilities", "none", ["trustworthy", "professional", "classic"],
          "Trust-first for security services: certifications, clients, 24/7 response, contact."),
        D("Steel Statement", "Steel", 1, "statement", "sharp", "tonal", "display", "airy", "centered", "outline",
          "black-and-white portraits, steel and concrete", "none", ["bold", "strong", "minimal"],
          "Strong, minimal statement with condensed capitals for close protection and premium security."),
    ],
    "creative_agency": [
        D("Gallery", "Gallery White", 1, "oversized", "sharp", "border", "light", "airy", "minimal", "underline",
          "large case-study images, white space", "subtle", ["minimal", "elegant"],
          "Work-first, gallery-like portfolio with oversized type."),
        D("Bold Studio", "Bold Studio", 0, "bento", "pill", "outline", "display", "balanced", "pill", "solid",
          "colorful collages, stickers, motion", "expressive", ["bold", "playful", "creative"],
          "Loud, playful agency with bento case studies and personality."),
        D("Darkroom", "Darkroom", 2, "fullbleed", "sharp", "tonal", "tight", "compact", "split", "outline",
          "cinematic photography, film grain", "expressive", ["dark", "artistic"],
          "Cinematic dark portfolio for photographers and film studios."),
    ],
    "media_entertainment": [
        D("Stage Lights", "Stage Lights", 0, "fullbleed", "sharp", "outline", "display", "compact", "split", "solid",
          "concert lights, crowds, motion blur", "expressive", ["bold", "energetic", "dark"],
          "Poster-like line-up, dates and tickets for festivals and venues."),
        D("Velvet Programme", "Velvet Curtain", 1, "masthead", "sharp", "border", "editorial", "balanced", "centered", "underline",
          "theatre stages, rehearsals, portraits", "subtle", ["classic", "elegant"],
          "Programme-style layout for theatres, cinemas and classical music."),
        D("Pop Stream", "Pop", 2, "bento", "pill", "shadow", "friendly", "balanced", "pill", "solid",
          "album art, creators, colorful covers", "expressive", ["playful", "colorful", "modern"],
          "Streaming-app energy with rounded tiles for content discovery."),
    ],
    "gaming": [
        D("Arcade Neon", "Arcade Neon", 0, "fullbleed", "sharp", "outline", "display", "compact", "split", "solid",
          "key art, neon, characters in action", "expressive", ["dark", "vibrant", "futuristic"],
          "Key-art hero and HUD-like details for action games."),
        D("Quest Casual", "Quest", 1, "bento", "pill", "shadow", "friendly", "balanced", "pill", "solid",
          "cute characters, bright scenes, app screens", "expressive", ["playful", "cheerful"],
          "Friendly bento for casual and mobile games."),
        D("Tactical", "Tactical", 2, "split", "soft", "border", "mono", "balanced", "minimal", "outline",
          "gritty environments, maps, gear", "subtle", ["serious", "dark"],
          "Grounded tactical style for strategy and shooters."),
    ],
    "automotive_mobility": [
        D("Showroom", "Showroom", 0, "fullbleed", "sharp", "border", "display", "airy", "centered", "underline",
          "studio car shots, reflections, dark floor", "subtle", ["luxury", "premium", "dark"],
          "Car-as-hero showroom with spaced capitals and dark studio feel."),
        D("Workshop", "Workshop", 1, "split", "soft", "outline", "display", "compact", "split", "solid",
          "mechanics at work, tools, real cars", "none", ["bold", "industrial", "strong"],
          "Practical garage/service look: services, prices, booking and reviews."),
        D("Route Planner", "Route Blue", 2, "showcase", "round", "shadow", "tight", "balanced", "pill", "solid",
          "maps, app screens, fleets on the road", "subtle", ["modern", "clean", "professional"],
          "App-led mobility and logistics with tracking and coverage."),
    ],
    "eco_agri_energy": [
        D("Field to Table", "Field & Clay", 0, "fullbleed", "soft", "tonal", "editorial", "airy", "split", "solid",
          "fields, harvest, farmers' hands, seasons", "subtle", ["natural", "organic", "rustic"],
          "Landscape-led farm story with products, seasons and visits."),
        D("Forest Trust", "Forest", 2, "split", "sharp", "border", "display", "balanced", "centered", "outline",
          "forests, measurement, people in nature", "none", ["calm", "trustworthy"],
          "Credible, steady look for conservation and certification."),
        D("Clean Energy", "Clean Energy", 1, "bento", "round", "shadow", "tight", "balanced", "pill", "solid",
          "solar panels, charts, modern homes", "expressive", ["modern", "fresh", "tech"],
          "Modern clean-tech bento with savings calculator and impact numbers."),
    ],
    "events_wedding": [
        D("Ivory & Sage", "Ivory & Sage", 0, "fullbleed", "soft", "tonal", "light", "airy", "centered", "underline",
          "soft-focus ceremony photos, florals, natural light", "subtle", ["elegant", "romantic", "natural"],
          "Romantic, airy invitation-like layout."),
        D("Blush Atelier", "Blush & Gold", 2, "split", "round", "shadow", "editorial", "balanced", "split", "solid",
          "styled details, rings, stationery", "subtle", ["romantic", "feminine"],
          "Planner portfolio with packages and enquiry form."),
        D("Gala Night", "Gala Night", 1, "oversized", "sharp", "border", "display", "balanced", "minimal", "outline",
          "evening venues, lights, black tie", "expressive", ["dark", "luxury", "elegant"],
          "Glamorous evening events and galas."),
    ],
    "social_community": [
        D("Friendly Feed", "Friendly Blue", 0, "showcase", "round", "shadow", "friendly", "balanced", "pill", "solid",
          "app screens with real community content", "subtle", ["friendly", "modern"],
          "App-first community with feed preview and download CTA."),
        D("Warm Circle", "Warm Circle", 1, "bento", "pill", "outline", "tight", "balanced", "split", "solid",
          "candid group photos, stickers", "expressive", ["warm", "playful", "cheerful"],
          "Playful bento of groups, events and member stories."),
        D("Late Chat", "Late Chat", 2, "statement", "soft", "tonal", "mono", "compact", "minimal", "outline",
          "dark UI, messages, privacy cues", "subtle", ["dark", "minimal"],
          "Minimal dark statement for messaging and private communities."),
    ],
    "pets": [
        D("Happy Paws", "Happy Paws", 0, "bento", "pill", "outline", "friendly", "balanced", "pill", "solid",
          "happy pets, owners, playful moments", "expressive", ["playful", "friendly", "cheerful"],
          "Playful tiles for pet shops, grooming and apps."),
        D("Vet Clinic", "Vet Care", 1, "split", "soft", "border", "tight", "balanced", "split", "solid",
          "vets with animals, clean clinic", "none", ["calm", "professional", "trustworthy"],
          "Trustworthy clinic: services, emergency number and booking."),
        D("Meadow", "Meadow", 2, "fullbleed", "round", "tonal", "editorial", "airy", "centered", "underline",
          "pets outdoors, meadows, natural light", "subtle", ["natural", "warm", "calm"],
          "Natural, warm storytelling for breeders, shelters and pet food."),
    ],
    "florist_garden": [
        D("Garden Rose", "Garden Rose", 0, "split", "round", "tonal", "light", "airy", "centered", "underline",
          "bouquets on soft backgrounds, petals", "subtle", ["romantic", "soft", "elegant"],
          "Romantic florist with bouquets, occasions and delivery."),
        D("Greenhouse", "Greenhouse", 1, "bento", "pill", "shadow", "friendly", "balanced", "pill", "solid",
          "plants in pots, greenhouse light", "expressive", ["fresh", "natural", "organic"],
          "Plant-shop bento with care levels and categories."),
        D("Dried & Wild", "Dried Bouquet", 2, "oversized", "sharp", "border", "editorial", "balanced", "minimal", "outline",
          "dried flowers, textures, earthy still life", "subtle", ["warm", "rustic"],
          "Editorial, earthy look for workshops and dried-flower studios."),
    ],
}

DIMENSIONS = ("hero", "shape", "surface", "type", "density", "nav", "button", "palette", "font", "motion")


# Which direction leads when the brief has no mood words, per product type
# (index into the family's three directions).
PREFERRED = {
    "Construction/Architecture": 2, "Home Services (Plumber/Electrician)": 2, "Architecture / Interior": 1,
    "Church/Religious Organization": 2, "Non-profit/Charity": 1, "Crowdfunding Platform": 1, "Grant / Funding Portal": 0,
    "Photography Studio": 2, "Portfolio/Personal": 0, "Museum/Gallery": 0,
    "Veterinary Clinic": 1, "Senior Care/Elderly": 2, "Mental Health App": 1,
    "Brewery/Winery": 1, "Food Delivery / On-Demand": 2,
    "Theater/Cinema": 1, "Music Streaming": 2, "Podcast Platform": 2,
    "Banking/Traditional Finance": 0, "Personal Finance Tracker": 1, "Financial Dashboard": 2,
    "Logistics/Delivery": 2, "Ride Hailing / Transportation": 2, "EV/Charging Ecosystem": 2,
    "Sustainable Energy / Climate Tech": 2, "Developer Tool / IDE": 1, "API Developer Portal": 1,
    "Childcare/Daycare": 1, "Parenting & Baby Tracker": 1,
    "B2B Service": 1,  # consulting -> Modern Advisory; physical security -> Shield Trust
}


def _rank(dirs, moods, preferred=None):
    moods = set(moods)
    return sorted(range(len(dirs)), key=lambda i: (-len(moods & set(dirs[i]["tags"])), 0 if i == preferred else 1, i))


def directions_for(family_id, moods=(), user_colors=None, avoid=(), palette_override=None, product_type=None):
    """Three complete directions for a family, best mood match first.

    user_colors (list of hex) or palette_override (a curated palette name of
    this family) replace each direction's own palette; layout, shape, type
    and fonts stay distinct so the three directions still differ."""
    fam = pal.FAMILIES[family_id]
    dirs = DIRECTIONS[family_id]
    forced = next((x for x in fam["palettes"] if x["name"] == palette_override), None)
    out = []
    for i in _rank(dirs, moods, PREFERRED.get(product_type)):
        d = dirs[i]
        p = forced or next(x for x in fam["palettes"] if x["name"] == d["palette"])
        f = fam["fonts"][d["font"]]
        mode = p["mode"]
        if user_colors:
            chroma = [c for c in user_colors if not pal.is_near_white(c)] or [p["primary"]]
            whites = len(chroma) < len(user_colors)
            colors = pal.build_palette(
                chroma[0], chroma[1] if len(chroma) > 1 else None,
                chroma[2] if len(chroma) > 2 else (chroma[1] if len(chroma) > 1 else p["accent"]),
                background="#FFFFFF" if whites and mode == "light" else None, mode=mode,
                notes="Your colors, adapted to this direction")
        else:
            colors = pal.build_palette(p["primary"], p["secondary"], p["accent"], p["background"],
                                       p["foreground"], mode, notes=f"{fam['label']} — {p['name']}")
        fonts = pal.font_pair(f["heading"], f["body"], f["mood"])
        fonts["best_for"] = fam["label"]
        out.append({
            "id": f"{family_id}:{i}", "name": d["name"], "rationale": d["rationale"], "tags": d["tags"],
            "palette_name": "Your colors" if user_colors else p["name"], "mode": mode,
            "colors": colors, "typography": fonts,
            "layout": {k: d[k] for k in ("hero", "shape", "surface", "type", "density", "nav", "button", "motion")},
            "imagery": d["imagery"],
            "shape_tokens": SHAPE[d["shape"]], "type_tokens": TYPE[d["type"]], "spacing_tokens": DENSITY[d["density"]],
        })
    return out
