"""
Category blueprints: the sections real sites in each industry use, with
realistic sample copy in English and Romanian, so previews look like a
believable website for that business instead of a generic style sheet.

Section types (rendered by service/render.py):
  services, menu, pricing, team, testimonials, stats, steps, gallery,
  products, articles, faq, hours, booking, logos
Items are tuples: (en_a, en_b, ro_a, ro_b[, extra]) - extra is a price,
number or similar language-neutral value.
"""

S = lambda kind, en, ro, items, **kw: {"type": kind, "title": {"en": en, "ro": ro}, "items": items, **kw}

CONTENT = {
    "news_editorial": {
        "brand": ("The Transylvanian Ledger", "Cotidianul Ardealului"),
        "nav": (["Politics", "Business", "Culture", "Opinion"], ["Politică", "Economie", "Cultură", "Opinii"]),
        "hero": (("City council approves new tram line through the old town", "Construction starts in spring; residents get a say on the final route.", "Read the story", "Subscribe"),
                 ("Consiliul local aprobă noua linie de tramvai prin centrul vechi", "Lucrările încep în primăvară; locuitorii decid traseul final.", "Citește articolul", "Abonează-te")),
        "sections": [
            S("articles", "Top stories", "Cele mai citite", [
                ("Regional airport breaks passenger record", "Business · 4 min", "Aeroportul regional bate recordul de pasageri", "Economie · 4 min"),
                ("Inside the restoration of a 14th-century church", "Culture · 9 min", "Restaurarea unei biserici din secolul XIV", "Cultură · 9 min"),
                ("What the new budget means for your family", "Analysis · 6 min", "Ce înseamnă noul buget pentru familia ta", "Analiză · 6 min"),
                ("Winter festival line-up announced", "Events · 3 min", "Programul festivalului de iarnă", "Evenimente · 3 min")]),
            S("stats", "Independent since 2009", "Independenți din 2009", [
                ("1.2M", "monthly readers", "1,2 mil.", "cititori lunar"), ("38", "journalists", "38", "jurnaliști"), ("2", "languages", "2", "limbi")]),
            S("testimonials", "Why readers stay", "De ce rămân cititorii", [
                ("Finally local news I can trust, in both languages.", "Ioana, Cluj-Napoca", "În sfârșit, știri locale de încredere, în ambele limbi.", "Ioana, Cluj-Napoca")]),
            S("pricing", "Support independent journalism", "Susține jurnalismul independent", [
                ("Reader", "Daily newsletter, 10 articles/month", "Cititor", "Newsletter zilnic, 10 articole/lună", "Free"),
                ("Supporter", "Unlimited articles, no ads", "Susținător", "Articole nelimitate, fără reclame", "€4/mo"),
                ("Patron", "Everything + events & archive", "Mecena", "Totul + evenimente și arhivă", "€9/mo")]),
        ],
    },
    "ecommerce_retail": {
        "brand": ("Atelier Nord", "Atelier Nord"),
        "nav": (["New in", "Women", "Men", "Sale"], ["Noutăți", "Femei", "Bărbați", "Reduceri"]),
        "hero": (("Everyday pieces, made to last", "Natural fabrics, fair production, free returns for 30 days.", "Shop new arrivals", "Browse the lookbook"),
                 ("Piese de zi cu zi, făcute să dureze", "Materiale naturale, producție corectă, retur gratuit 30 de zile.", "Vezi noutățile", "Răsfoiește lookbook-ul")),
        "sections": [
            S("products", "Bestsellers", "Cele mai vândute", [
                ("Linen shirt", "4 colours", "Cămașă din in", "4 culori", "€59"), ("Wool cardigan", "Merino", "Cardigan din lână", "Merinos", "€89"),
                ("Canvas tote", "Organic cotton", "Sacoșă din pânză", "Bumbac organic", "€29"), ("Leather belt", "Handmade", "Curea din piele", "Lucrată manual", "€45")]),
            S("services", "Why shop with us", "De ce să cumperi de la noi", [
                ("Free shipping over €50", "Delivered in 1–3 days", "Livrare gratuită peste 250 lei", "Livrare în 1–3 zile"),
                ("30-day returns", "No questions asked", "Retur 30 de zile", "Fără întrebări"),
                ("Fairly made", "Audited workshops in Europe", "Produs corect", "Ateliere auditate în Europa")]),
            S("testimonials", "Customer reviews", "Recenzii", [
                ("The linen shirt is the best thing I bought this year.", "Maria · ★★★★★", "Cămașa din in e cel mai bun lucru cumpărat anul ăsta.", "Maria · ★★★★★")]),
            S("faq", "Questions", "Întrebări", [
                ("How do returns work?", "Print the label from your account and drop the parcel at any locker.", "Cum funcționează returul?", "Printezi eticheta din cont și lași coletul în orice easybox."),
                ("Which sizes run small?", "Our shirts are true to size; knitwear runs slightly large.", "Ce mărimi sunt mai mici?", "Cămășile sunt pe mărime; tricotajele sunt ușor mai mari.")]),
        ],
    },
    "luxury_fashion": {
        "brand": ("MAISON VÉRA", "MAISON VÉRA"),
        "nav": (["Collections", "Atelier", "Journal", "Boutiques"], ["Colecții", "Atelier", "Jurnal", "Buticuri"]),
        "hero": (("The Autumn Collection", "Hand-finished in our Paris atelier. Limited pieces.", "Discover", "Book a private viewing"),
                 ("Colecția de toamnă", "Finisată manual în atelierul nostru. Piese limitate.", "Descoperă", "Programează o vizionare privată")),
        "sections": [
            S("gallery", "The collection", "Colecția", [("Look 01", "", "Ținuta 01", ""), ("Look 02", "", "Ținuta 02", ""), ("Look 03", "", "Ținuta 03", "")]),
            S("services", "The house", "Casa", [
                ("Savoir-faire", "Every piece takes 40 hours of handwork.", "Savoir-faire", "Fiecare piesă necesită 40 de ore de lucru manual."),
                ("Made to measure", "Private fittings by appointment.", "La comandă", "Probe private, cu programare."),
                ("Lifetime care", "Complimentary repairs, for life.", "Îngrijire pe viață", "Reparații gratuite, pe viață.")]),
            S("products", "Signature pieces", "Piese emblematice", [
                ("The Vera bag", "Calfskin", "Geanta Vera", "Piele de vițel", "€2,400"), ("Silk carré", "90 × 90 cm", "Eșarfă din mătase", "90 × 90 cm", "€390"),
                ("Cashmere coat", "Double-faced", "Palton din cașmir", "Cu două fețe", "€3,100")]),
        ],
    },
    "restaurant_food": {
        "brand": ("Casa Olivia", "Casa Olivia"),
        "nav": (["Menu", "Reservations", "Events", "Contact"], ["Meniu", "Rezervări", "Evenimente", "Contact"]),
        "hero": (("Seasonal cooking, open fire, old friends", "Lunch and dinner Tuesday to Sunday in the heart of the old town.", "Book a table", "See the menu"),
                 ("Bucătărie de sezon, foc deschis, prieteni vechi", "Prânz și cină de marți până duminică, în centrul vechi.", "Rezervă o masă", "Vezi meniul")),
        "sections": [
            S("menu", "Tonight's menu", "Meniul de azi", [
                ("Burrata & roasted tomatoes", "basil oil, sourdough", "Burrata cu roșii coapte", "ulei de busuioc, pâine cu maia", "42 lei"),
                ("Hand-cut tagliatelle", "wild mushrooms, parmesan", "Tagliatelle făcute în casă", "ciuperci de pădure, parmezan", "58 lei"),
                ("Lamb shoulder, 12 hours", "polenta, rosemary jus", "Spată de miel, 12 ore", "mămăligă, sos cu rozmarin", "96 lei"),
                ("Tiramisu della casa", "mascarpone, espresso", "Tiramisu della casa", "mascarpone, espresso", "34 lei")]),
            S("gallery", "From our kitchen", "Din bucătăria noastră", [("Open fire", "", "Foc deschis", ""), ("Fresh pasta", "", "Paste proaspete", ""), ("Terrace", "", "Terasa", "")]),
            S("testimonials", "Guests say", "Ce spun oaspeții", [
                ("The lamb alone is worth the trip.", "Gault & Millau", "Doar mielul merită drumul.", "Gault & Millau")]),
            S("hours", "Hours & location", "Program și locație", [
                ("Tue – Thu", "12:00 – 22:00", "Mar – Joi", "12:00 – 22:00"), ("Fri – Sat", "12:00 – 23:30", "Vin – Sâm", "12:00 – 23:30"), ("Sunday", "12:00 – 17:00", "Duminică", "12:00 – 17:00")],
              address=("Piața Muzeului 4, Cluj-Napoca", "Piața Muzeului 4, Cluj-Napoca")),
        ],
    },
    "cafe_bakery": {
        "brand": ("Maia Bakery", "Brutăria Maia"),
        "nav": (["Today's bakes", "Coffee", "Order", "Visit"], ["Coacem azi", "Cafea", "Comandă", "Vizitează-ne"]),
        "hero": (("Baked before sunrise", "Sourdough, pastries and specialty coffee from 7 am.", "Pre-order for pickup", "Our story"),
                 ("Copt înainte de răsărit", "Pâine cu maia, patiserie și cafea de specialitate de la 7.", "Comandă pentru ridicare", "Povestea noastră")),
        "sections": [
            S("menu", "Today's bakes", "Coacem azi", [
                ("Country sourdough", "48-hour fermentation", "Pâine cu maia", "fermentată 48 de ore", "18 lei"),
                ("Cardamom bun", "our bestseller", "Chec cu cardamom", "cel mai vândut", "12 lei"),
                ("Flat white", "Ethiopian single origin", "Flat white", "Etiopia, single origin", "15 lei")]),
            S("steps", "Order ahead", "Comandă din timp", [
                ("Choose", "Pick from today's bakes", "Alege", "Din ce coacem azi"), ("Pay", "Online in seconds", "Plătește", "Online, în câteva secunde"),
                ("Pick up", "Skip the queue", "Ridică", "Fără coadă")]),
            S("hours", "Visit us", "Vino la noi", [("Mon – Fri", "07:00 – 18:00", "Lun – Vin", "07:00 – 18:00"), ("Sat – Sun", "08:00 – 15:00", "Sâm – Dum", "08:00 – 15:00")],
              address=("Str. Memorandumului 12", "Str. Memorandumului 12")),
        ],
    },
    "hospitality_travel": {
        "brand": ("Pensiunea Brazilor", "Pensiunea Brazilor"),
        "nav": (["Rooms", "Experiences", "Dining", "Book"], ["Camere", "Experiențe", "Restaurant", "Rezervă"]),
        "hero": (("Wake up above the clouds", "Eight rooms, one fireplace and the whole Apuseni at your door.", "Check availability", "Explore rooms"),
                 ("Trezește-te deasupra norilor", "Opt camere, un șemineu și Munții Apuseni la ușa ta.", "Verifică disponibilitatea", "Vezi camerele")),
        "sections": [
            S("products", "Rooms", "Camere", [
                ("Forest double", "2 guests · balcony", "Dublă cu vedere la pădure", "2 persoane · balcon", "€85"),
                ("Family loft", "4 guests · fireplace", "Mansardă de familie", "4 persoane · șemineu", "€140"),
                ("Panorama suite", "2 guests · hot tub", "Suită panoramică", "2 persoane · ciubăr", "€190")]),
            S("services", "Experiences", "Experiențe", [
                ("Guided hikes", "Caves, waterfalls and ridges", "Drumeții ghidate", "Peșteri, cascade și creste"),
                ("Farm-to-table dinners", "Local produce, wood oven", "Cine cu produse locale", "Din gospodărie, la cuptor"),
                ("Wellness", "Sauna and outdoor hot tub", "Relaxare", "Saună și ciubăr în aer liber")]),
            S("testimonials", "Guest reviews", "Recenzii", [("The quietest, kindest place we have stayed.", "Booking.com · 9.7", "Cel mai liniștit și primitor loc în care am stat.", "Booking.com · 9,7")]),
            S("booking", "Plan your stay", "Planifică șederea", [("Check-in", "", "Sosire", ""), ("Check-out", "", "Plecare", ""), ("Guests", "", "Persoane", "")]),
        ],
    },
    "health_medical": {
        "brand": ("Clinica Vitalis", "Clinica Vitalis"),
        "nav": (["Specialties", "Doctors", "Prices", "Contact"], ["Specialități", "Medici", "Prețuri", "Contact"]),
        "hero": (("Care you can understand", "Same-week appointments with specialists. All major insurers accepted.", "Book an appointment", "Find a doctor"),
                 ("Îngrijire pe care o înțelegi", "Programări la specialiști în aceeași săptămână. Acceptăm toate asigurările mari.", "Programează-te", "Găsește un medic")),
        "sections": [
            S("services", "Specialties", "Specialități", [
                ("Cardiology", "ECG, echo, Holter", "Cardiologie", "EKG, ecografie, Holter"), ("Pediatrics", "From newborn to teen", "Pediatrie", "De la nou-născut la adolescent"),
                ("Dermatology", "Skin checks, treatments", "Dermatologie", "Control, tratamente"), ("Lab tests", "Results in 24 h", "Analize", "Rezultate în 24 h")]),
            S("team", "Our doctors", "Medicii noștri", [
                ("Dr. Ana Pop", "Cardiologist", "Dr. Ana Pop", "Cardiolog"), ("Dr. Mihai Rus", "Pediatrician", "Dr. Mihai Rus", "Pediatru"),
                ("Dr. Elena Ilieș", "Dermatologist", "Dr. Elena Ilieș", "Dermatolog")]),
            S("stats", "Why patients choose us", "De ce ne aleg pacienții", [("4.9", "Google rating", "4,9", "rating Google"), ("24 h", "lab results", "24 h", "rezultate analize"), ("15", "specialties", "15", "specialități")]),
            S("faq", "Before your visit", "Înainte de consultație", [
                ("Do you accept my insurance?", "We work with all major private insurers and the national health fund.", "Acceptați asigurarea mea?", "Lucrăm cu toți asigurătorii privați mari și cu CNAS."),
                ("Can I book online?", "Yes, choose a doctor and time in under a minute.", "Pot face programare online?", "Da, alegi medicul și ora în mai puțin de un minut.")]),
        ],
    },
    "dental": {
        "brand": ("Dent Studio", "Dent Studio"),
        "nav": (["Treatments", "Prices", "Team", "Book"], ["Tratamente", "Prețuri", "Echipa", "Programare"]),
        "hero": (("A calmer visit to the dentist", "Painless treatments, clear prices, evening appointments.", "Book a check-up", "See prices"),
                 ("O vizită mai liniștită la dentist", "Tratamente fără durere, prețuri clare, programări seara.", "Programează un control", "Vezi prețurile")),
        "sections": [
            S("pricing", "Clear prices", "Prețuri clare", [
                ("Check-up & cleaning", "Exam, scaling, polishing", "Control și igienizare", "Consult, detartraj, periaj", "250 lei"),
                ("Whitening", "In-office, one session", "Albire", "În cabinet, o ședință", "1.200 lei"),
                ("Implant", "Including crown", "Implant", "Cu coroană inclusă", "4.500 lei")]),
            S("steps", "How it works", "Cum funcționează", [
                ("Book online", "Pick a time that suits you", "Programează online", "Alegi ora potrivită"), ("Free plan", "3D scan and a written quote", "Plan gratuit", "Scanare 3D și ofertă scrisă"),
                ("Treatment", "Comfortable, step by step", "Tratament", "Confortabil, pas cu pas")]),
            S("testimonials", "Patients say", "Ce spun pacienții", [("I used to be terrified. Now I actually look forward to my visits.", "Andrei, 34", "Îmi era groază. Acum chiar aștept vizitele.", "Andrei, 34")]),
        ],
    },
    "wellness_mind": {
        "brand": ("Still", "Still"),
        "nav": (["Practices", "Courses", "Retreats", "App"], ["Practici", "Cursuri", "Retreat-uri", "Aplicația"]),
        "hero": (("Ten quiet minutes a day", "Guided meditations and breathwork for busy minds.", "Start free", "Try a session"),
                 ("Zece minute de liniște pe zi", "Meditații ghidate și exerciții de respirație pentru minți ocupate.", "Începe gratuit", "Încearcă o sesiune")),
        "sections": [
            S("services", "Find your practice", "Găsește-ți practica", [
                ("Sleep", "Wind down in 12 minutes", "Somn", "Relaxare în 12 minute"), ("Focus", "Breathwork before deep work", "Concentrare", "Respirație înainte de lucru"),
                ("Calm", "Ease anxious moments", "Calm", "Pentru momentele de anxietate")]),
            S("steps", "A gentle start", "Un început blând", [("Day 1", "Breathe for three minutes", "Ziua 1", "Respiră trei minute"), ("Week 1", "Build a daily ritual", "Săptămâna 1", "Construiește un ritual"), ("Month 1", "Notice the difference", "Luna 1", "Observă diferența")]),
            S("pricing", "Membership", "Abonament", [("Free", "7 sessions", "Gratuit", "7 sesiuni", "€0"), ("Yearly", "Full library, offline", "Anual", "Toată biblioteca, offline", "€49/yr")]),
        ],
    },
    "beauty_spa": {
        "brand": ("Lumière Spa", "Lumière Spa"),
        "nav": (["Treatments", "Rituals", "Gift cards", "Book"], ["Tratamente", "Ritualuri", "Vouchere", "Programare"]),
        "hero": (("Time, made just for you", "Facials, massages and rituals with natural botanicals.", "Book a treatment", "Buy a gift card"),
                 ("Timp, doar pentru tine", "Tratamente faciale, masaje și ritualuri cu ingrediente naturale.", "Programează-te", "Cumpără un voucher")),
        "sections": [
            S("menu", "Treatments", "Tratamente", [
                ("Signature facial", "60 min · glow & hydration", "Tratament facial signature", "60 min · luminozitate și hidratare", "320 lei"),
                ("Hot stone massage", "75 min", "Masaj cu pietre calde", "75 min", "380 lei"),
                ("Couple's ritual", "120 min · sauna included", "Ritual pentru cuplu", "120 min · saună inclusă", "790 lei")]),
            S("gallery", "The space", "Spațiul", [("Treatment room", "", "Cabinet", ""), ("Relaxation lounge", "", "Zona de relaxare", ""), ("Botanicals", "", "Ingrediente", "")]),
            S("testimonials", "Guests say", "Ce spun clientele", [("The most relaxing two hours of my year.", "Irina", "Cele mai relaxante două ore din an.", "Irina")]),
        ],
    },
    "fitness_sport": {
        "brand": ("FORGE", "FORGE"),
        "nav": (["Classes", "Coaches", "Membership", "Schedule"], ["Clase", "Antrenori", "Abonamente", "Orar"]),
        "hero": (("Stronger every week", "Strength, conditioning and boxing. First week free.", "Start your free week", "View schedule"),
                 ("Mai puternic în fiecare săptămână", "Forță, condiție fizică și box. Prima săptămână gratuită.", "Începe săptămâna gratuită", "Vezi orarul")),
        "sections": [
            S("services", "Classes", "Clase", [
                ("Strength", "Barbell basics to PRs", "Forță", "De la bază la recorduri"), ("Conditioning", "45-minute HIIT", "Condiție fizică", "HIIT de 45 de minute"),
                ("Boxing", "Technique & sparring", "Box", "Tehnică și sparring"), ("Mobility", "Recover and move better", "Mobilitate", "Recuperare și mișcare")]),
            S("stats", "Results", "Rezultate", [("600+", "members", "600+", "membri"), ("40", "classes a week", "40", "clase pe săptămână"), ("6", "coaches", "6", "antrenori")]),
            S("pricing", "Membership", "Abonamente", [
                ("Drop-in", "One class", "Ședință", "O clasă", "50 lei"), ("Unlimited", "All classes, open gym", "Nelimitat", "Toate clasele, sală liberă", "290 lei/lună"),
                ("Personal", "4 PT sessions", "Personal", "4 ședințe PT", "600 lei")]),
            S("team", "Coaches", "Antrenori", [("Radu", "Head coach", "Radu", "Antrenor principal"), ("Bianca", "Boxing", "Bianca", "Box"), ("Vlad", "Strength", "Vlad", "Forță")]),
        ],
    },
    "legal_professional": {
        "brand": ("Moldovan & Partners", "Moldovan & Asociații"),
        "nav": (["Practice areas", "Team", "Results", "Contact"], ["Domenii", "Echipa", "Rezultate", "Contact"]),
        "hero": (("Clear advice when it matters most", "Business, property and family law for clients across Transylvania since 1998.", "Request a consultation", "Our practice areas"),
                 ("Consultanță clară când contează cel mai mult", "Drept comercial, imobiliar și al familiei pentru clienți din toată Transilvania, din 1998.", "Solicită o consultație", "Domenii de practică")),
        "sections": [
            S("services", "Practice areas", "Domenii de practică", [
                ("Corporate & commercial", "Contracts, M&A, disputes", "Drept comercial", "Contracte, fuziuni, litigii"), ("Real estate", "Transactions and zoning", "Imobiliare", "Tranzacții și urbanism"),
                ("Family law", "Divorce, custody, estates", "Dreptul familiei", "Divorț, custodie, succesiuni"), ("Employment", "Employers and employees", "Dreptul muncii", "Angajatori și angajați")]),
            S("stats", "Results", "Rezultate", [("25", "years", "25", "de ani"), ("1,400+", "cases closed", "1.400+", "dosare închise"), ("92%", "favourable outcomes", "92%", "soluții favorabile")]),
            S("team", "Partners", "Parteneri", [("Ana Moldovan", "Managing partner", "Ana Moldovan", "Partener coordonator"), ("Victor Ene", "Litigation", "Victor Ene", "Litigii"), ("Diana Bota", "Real estate", "Diana Bota", "Imobiliare")]),
            S("booking", "Request a consultation", "Solicită o consultație", [("Name", "", "Nume", ""), ("Case type", "", "Tipul cazului", ""), ("Phone", "", "Telefon", "")]),
        ],
    },
    "finance_banking": {
        "brand": ("Carpathia Bank", "Banca Carpathia"),
        "nav": (["Accounts", "Loans", "Investing", "Business"], ["Conturi", "Credite", "Investiții", "Firme"]),
        "hero": (("Banking that respects your time", "Open an account in 8 minutes. No branch visit, no hidden fees.", "Open an account", "Compare accounts"),
                 ("O bancă ce îți respectă timpul", "Deschizi cont în 8 minute. Fără drum la sucursală, fără comisioane ascunse.", "Deschide un cont", "Compară conturile")),
        "sections": [
            S("pricing", "Accounts", "Conturi", [
                ("Everyday", "Free card, instant transfers", "Standard", "Card gratuit, transferuri instant", "0 lei"),
                ("Plus", "Travel insurance, 3 currencies", "Plus", "Asigurare de călătorie, 3 valute", "15 lei/lună"),
                ("Private", "Dedicated banker", "Private", "Bancher dedicat", "On request")]),
            S("stats", "Trusted by", "Ne aleg", [("1.8M", "customers", "1,8 mil.", "clienți"), ("4.8", "app rating", "4,8", "rating aplicație"), ("€100k", "deposits guaranteed", "100.000 €", "depozite garantate")]),
            S("faq", "Questions", "Întrebări", [("Is my money safe?", "Deposits are guaranteed up to €100,000 by the national fund.", "Banii mei sunt în siguranță?", "Depozitele sunt garantate până la 100.000 € de FGDB.")]),
        ],
    },
    "fintech_crypto": {
        "brand": ("Lumen", "Lumen"),
        "nav": (["Product", "Pricing", "Security", "Developers"], ["Produs", "Prețuri", "Securitate", "Dezvoltatori"]),
        "hero": (("Move money at the speed of chat", "Multi-currency wallet, instant payouts and crypto, in one app.", "Get the app", "See how it works"),
                 ("Trimite bani cât ai trimite un mesaj", "Portofel multi-valută, plăți instant și cripto, într-o singură aplicație.", "Descarcă aplicația", "Vezi cum funcționează")),
        "sections": [
            S("services", "Everything in one wallet", "Totul într-un portofel", [
                ("30+ currencies", "Real exchange rate", "30+ valute", "Curs real de schimb"), ("Instant payouts", "To any EU account", "Plăți instant", "În orice cont din UE"),
                ("Crypto", "Buy, hold, send", "Cripto", "Cumperi, păstrezi, trimiți")]),
            S("stats", "Live numbers", "Cifre live", [("€2.1B", "moved this year", "2,1 mld. €", "transferați anul acesta"), ("0.4s", "average transfer", "0,4 s", "transfer mediu"), ("99.99%", "uptime", "99,99%", "disponibilitate")]),
            S("logos", "Regulated and audited", "Reglementat și auditat", [("EMI licence", "", "Licență EMI", ""), ("SOC 2", "", "SOC 2", ""), ("PCI DSS", "", "PCI DSS", "")]),
        ],
    },
    "real_estate_architecture": {
        "brand": ("Arca Estates", "Arca Imobiliare"),
        "nav": (["Buy", "Rent", "Sell", "Projects"], ["Cumpără", "Închiriază", "Vinde", "Proiecte"]),
        "hero": (("Find a home that fits your life", "Hand-picked homes and new developments in Cluj and Brașov.", "Search homes", "Value my property"),
                 ("Găsește casa potrivită vieții tale", "Locuințe selectate și ansambluri noi în Cluj și Brașov.", "Caută locuințe", "Evaluează proprietatea")),
        "sections": [
            S("products", "Featured listings", "Proprietăți recomandate", [
                ("3-room apartment, Grigorescu", "78 m² · balcony", "Apartament 3 camere, Grigorescu", "78 m² · balcon", "€189,000"),
                ("Villa with garden, Florești", "210 m² · 5 rooms", "Vilă cu grădină, Florești", "210 m² · 5 camere", "€385,000"),
                ("Studio, city centre", "36 m² · renovated", "Garsonieră, centru", "36 m² · renovată", "€92,000")]),
            S("steps", "How we work", "Cum lucrăm", [("Brief", "Tell us what you need", "Discuție", "Ne spui ce cauți"), ("Viewings", "Only homes that fit", "Vizionări", "Doar ce ți se potrivește"), ("Keys", "We handle the paperwork", "Cheile", "Ne ocupăm de acte")]),
            S("testimonials", "Clients say", "Ce spun clienții", [("They found our home in two weeks and handled everything.", "Familia Pop", "Ne-au găsit casa în două săptămâni și s-au ocupat de tot.", "Familia Pop")]),
        ],
    },
    "education": {
        "brand": ("Academia Nova", "Academia Nova"),
        "nav": (["Courses", "How it works", "Pricing", "For teams"], ["Cursuri", "Cum funcționează", "Prețuri", "Pentru firme"]),
        "hero": (("Learn skills that get you hired", "Live online courses with mentors and real projects.", "Browse courses", "Talk to an advisor"),
                 ("Învață abilități care te angajează", "Cursuri online live, cu mentori și proiecte reale.", "Vezi cursurile", "Vorbește cu un consilier")),
        "sections": [
            S("products", "Popular courses", "Cursuri populare", [
                ("Web development", "16 weeks · live", "Programare web", "16 săptămâni · live", "€890"),
                ("Data analysis", "10 weeks · live", "Analiză de date", "10 săptămâni · live", "€690"),
                ("UX design", "12 weeks · live", "Design UX", "12 săptămâni · live", "€790")]),
            S("stats", "Outcomes", "Rezultate", [("87%", "hired within 6 months", "87%", "angajați în 6 luni"), ("4,200", "graduates", "4.200", "absolvenți"), ("4.8", "course rating", "4,8", "rating cursuri")]),
            S("steps", "How it works", "Cum funcționează", [("Enrol", "Pick a course and start date", "Te înscrii", "Alegi cursul și data"), ("Build", "Weekly projects with a mentor", "Construiești", "Proiecte săptămânale cu mentor"), ("Graduate", "Portfolio and career support", "Absolvi", "Portofoliu și sprijin în carieră")]),
            S("faq", "Questions", "Întrebări", [("Can I pay in instalments?", "Yes, up to 12 monthly instalments, interest-free.", "Pot plăti în rate?", "Da, până la 12 rate lunare fără dobândă.")]),
        ],
    },
    "kids_family": {
        "brand": ("Little Explorers", "Micii Exploratori"),
        "nav": (["Activities", "Ages", "Parents", "Join"], ["Activități", "Vârste", "Părinți", "Înscriere"]),
        "hero": (("Learning that feels like play", "Letters, numbers and science games for ages 3–8.", "Try it free", "For parents"),
                 ("Învățare care pare joacă", "Litere, cifre și jocuri de științe pentru 3–8 ani.", "Încearcă gratuit", "Pentru părinți")),
        "sections": [
            S("services", "Activities", "Activități", [
                ("ABC adventures", "Letters with friendly characters", "Aventuri ABC", "Litere cu personaje prietenoase"), ("Number land", "Counting games", "Țara cifrelor", "Jocuri de numărat"),
                ("Little scientists", "Simple experiments", "Micii savanți", "Experimente simple"), ("Story time", "Read-along books", "Povești", "Cărți citite cu voce")]),
            S("steps", "For parents", "Pentru părinți", [("Safe", "No ads, no chat", "Sigur", "Fără reclame, fără chat"), ("Screen-time aware", "Gentle daily limits", "Timp controlat", "Limite zilnice blânde"), ("Progress", "Weekly report", "Progres", "Raport săptămânal")]),
            S("pricing", "Plans", "Planuri", [("Free", "3 activities a day", "Gratuit", "3 activități pe zi", "0 lei"), ("Family", "Unlimited, up to 3 kids", "Familie", "Nelimitat, până la 3 copii", "29 lei/lună")]),
        ],
    },
    "nonprofit_civic": {
        "brand": ("Fundația Speranța", "Fundația Speranța"),
        "nav": (["Our work", "Stories", "Get involved", "Donate"], ["Ce facem", "Povești", "Implică-te", "Donează"]),
        "hero": (("Every child deserves a warm meal and a good school", "We support 1,200 children in rural Transylvania every day.", "Donate monthly", "See our impact"),
                 ("Fiecare copil merită o masă caldă și o școală bună", "Sprijinim zilnic 1.200 de copii din satele Transilvaniei.", "Donează lunar", "Vezi impactul")),
        "sections": [
            S("stats", "Our impact in 2026", "Impactul nostru în 2026", [("1,200", "children supported", "1.200", "copii sprijiniți"), ("310,000", "meals served", "310.000", "mese servite"), ("94%", "stayed in school", "94%", "au rămas la școală")]),
            S("services", "How you can help", "Cum poți ajuta", [
                ("Donate", "€20 feeds a child for a month", "Donează", "100 lei hrănesc un copil o lună"), ("Volunteer", "Tutoring and summer camps", "Voluntariat", "Meditații și tabere de vară"),
                ("3.5% tax form", "Redirect part of your income tax", "Formularul 230", "Redirecționează 3,5% din impozit")]),
            S("testimonials", "Stories", "Povești", [("Because of the after-school program, I am the first in my family to go to university.", "Andreea, 19", "Datorită programului after-school sunt prima din familie care merge la facultate.", "Andreea, 19")]),
        ],
    },
    "saas_productivity": {
        "brand": ("Flowdesk", "Flowdesk"),
        "nav": (["Product", "Solutions", "Pricing", "Docs"], ["Produs", "Soluții", "Prețuri", "Documentație"]),
        "hero": (("Plan, track and ship work in one place", "Projects, docs and automations your whole team will actually use.", "Start free trial", "Book a demo"),
                 ("Planifici, urmărești și livrezi totul într-un singur loc", "Proiecte, documente și automatizări pe care echipa chiar le folosește.", "Începe gratuit", "Programează un demo")),
        "sections": [
            S("logos", "Trusted by 4,000+ teams", "Folosit de peste 4.000 de echipe", [("Northwind", "", "Northwind", ""), ("Acme", "", "Acme", ""), ("Globex", "", "Globex", ""), ("Initech", "", "Initech", "")]),
            S("services", "Features", "Funcționalități", [
                ("Boards & timelines", "Every view your team needs", "Panouri și cronologii", "Toate vizualizările necesare"), ("Docs", "Specs next to the work", "Documente", "Specificații lângă task-uri"),
                ("Automations", "No-code rules", "Automatizări", "Reguli fără cod"), ("Reports", "Real-time dashboards", "Rapoarte", "Dashboard-uri în timp real")]),
            S("pricing", "Pricing", "Prețuri", [("Free", "Up to 5 users", "Gratuit", "Până la 5 utilizatori", "€0"), ("Team", "Unlimited projects", "Echipă", "Proiecte nelimitate", "€8/user"), ("Business", "SSO, audit log", "Business", "SSO, jurnal de audit", "€16/user")]),
            S("faq", "FAQ", "Întrebări", [("Can I import from other tools?", "Yes: Trello, Asana, Jira and CSV in one click.", "Pot importa din alte aplicații?", "Da: Trello, Asana, Jira și CSV, cu un click.")]),
        ],
    },
    "dev_tools": {
        "brand": ("stackline", "stackline"),
        "nav": (["Docs", "Pricing", "Changelog", "GitHub"], ["Documentație", "Prețuri", "Noutăți", "GitHub"]),
        "hero": (("Deploy previews for every pull request", "Zero-config, open source core, runs in your cloud.", "Get started", "Read the docs"),
                 ("Preview pentru fiecare pull request", "Fără configurare, nucleu open source, rulează în cloud-ul tău.", "Începe", "Citește documentația")),
        "sections": [
            S("steps", "Quickstart", "Start rapid", [("Install", "npm i -g stackline", "Instalează", "npm i -g stackline"), ("Connect", "stackline init", "Conectează", "stackline init"), ("Ship", "git push", "Livrează", "git push")]),
            S("services", "Built for teams", "Construit pentru echipe", [("Ephemeral envs", "Spin up per branch", "Medii temporare", "Câte unul pe fiecare branch"), ("Secrets", "Encrypted, scoped", "Secrete", "Criptate, cu acces limitat"), ("Logs", "Streamed in real time", "Loguri", "În timp real")]),
            S("stats", "Open source", "Open source", [("18k", "GitHub stars", "18k", "stele GitHub"), ("240", "contributors", "240", "contributori"), ("MIT", "license", "MIT", "licență")]),
        ],
    },
    "ai_platform": {
        "brand": ("Lumen AI", "Lumen AI"),
        "nav": (["Product", "Use cases", "Pricing", "API"], ["Produs", "Utilizări", "Prețuri", "API"]),
        "hero": (("An assistant that knows your business", "Answers from your documents, in your tone, in 30 languages.", "Try it free", "Watch demo"),
                 ("Un asistent care îți cunoaște afacerea", "Răspunsuri din documentele tale, pe tonul tău, în 30 de limbi.", "Încearcă gratuit", "Vezi demo")),
        "sections": [
            S("services", "What teams use it for", "La ce îl folosesc echipele", [("Support", "Resolve 60% of tickets", "Suport", "Rezolvă 60% din tichete"), ("Sales", "Draft proposals in minutes", "Vânzări", "Oferte în câteva minute"), ("Knowledge", "Search every doc at once", "Cunoștințe", "Caută în toate documentele")]),
            S("stats", "Benchmarks", "Rezultate", [("92%", "answer accuracy", "92%", "acuratețe"), ("1.2s", "median response", "1,2 s", "timp de răspuns"), ("GDPR", "EU data residency", "GDPR", "date stocate în UE")]),
            S("pricing", "Plans", "Planuri", [("Starter", "1,000 answers/mo", "Starter", "1.000 răspunsuri/lună", "€29"), ("Pro", "Unlimited, integrations", "Pro", "Nelimitat, integrări", "€99")]),
        ],
    },
    "security_cyber": {
        "brand": ("Sentinel Guard", "Sentinel Guard"),
        "nav": (["Services", "Sectors", "About", "Contact"], ["Servicii", "Domenii", "Despre noi", "Contact"]),
        "hero": (("Protection you never have to think about", "Licensed close protection, guarding and 24/7 response across Romania and Cyprus.", "Request a risk assessment", "Our services"),
                 ("Protecție la care nu trebuie să te gândești", "Protecție apropiată autorizată, pază și intervenție 24/7 în România și Cipru.", "Solicită o evaluare de risc", "Serviciile noastre")),
        "sections": [
            S("services", "Services", "Servicii", [
                ("Close protection", "Discreet, trained officers", "Protecție apropiată", "Agenți discreți, instruiți"), ("Event security", "From galas to festivals", "Securitate evenimente", "De la gale la festivaluri"),
                ("Manned guarding", "Sites, offices, residences", "Pază", "Șantiere, birouri, reședințe"), ("Risk assessment", "Travel and venue audits", "Evaluare de risc", "Audit călătorii și locații")]),
            S("stats", "Readiness", "Pregătire", [("24/7", "operations centre", "24/7", "dispecerat"), ("< 15 min", "response in city", "< 15 min", "intervenție în oraș"), ("ISO 9001", "certified", "ISO 9001", "certificat")]),
            S("booking", "Confidential enquiry", "Solicitare confidențială", [("Name", "", "Nume", ""), ("Service", "", "Serviciu", ""), ("Phone", "", "Telefon", "")]),
        ],
    },
    "creative_agency": {
        "brand": ("Studio Ferestre", "Studio Ferestre"),
        "nav": (["Work", "Services", "Studio", "Contact"], ["Proiecte", "Servicii", "Studio", "Contact"]),
        "hero": (("We make brands people remember", "Identity, web and campaigns for ambitious companies.", "See our work", "Start a project"),
                 ("Facem branduri pe care oamenii le țin minte", "Identitate, web și campanii pentru companii ambițioase.", "Vezi proiectele", "Începe un proiect")),
        "sections": [
            S("gallery", "Selected work", "Proiecte alese", [("Rebrand · Nordic Coffee", "", "Rebranding · Nordic Coffee", ""), ("Website · Cluj Arena", "", "Website · Cluj Arena", ""), ("Campaign · Untold", "", "Campanie · Untold", "")]),
            S("services", "What we do", "Ce facem", [("Brand identity", "Strategy, naming, visual systems", "Identitate de brand", "Strategie, naming, sisteme vizuale"), ("Websites", "Design and development", "Website-uri", "Design și dezvoltare"), ("Campaigns", "Concept to launch", "Campanii", "De la concept la lansare")]),
            S("logos", "Clients", "Clienți", [("Banca Transilvania", "", "Banca Transilvania", ""), ("Bitdefender", "", "Bitdefender", ""), ("eMAG", "", "eMAG", "")]),
        ],
    },
    "media_entertainment": {
        "brand": ("Electric Castle Nights", "Nopțile Electric"),
        "nav": (["Line-up", "Tickets", "Venue", "Info"], ["Artiști", "Bilete", "Locație", "Info"]),
        "hero": (("Three nights. Forty artists. One castle.", "July 17–19 · Bonțida, Cluj", "Get tickets", "See the line-up"),
                 ("Trei nopți. Patruzeci de artiști. Un castel.", "17–19 iulie · Bonțida, Cluj", "Cumpără bilete", "Vezi artiștii")),
        "sections": [
            S("articles", "Line-up", "Artiști", [("Friday", "Headliner · Main stage", "Vineri", "Headliner · Scena principală"), ("Saturday", "Headliner · Main stage", "Sâmbătă", "Headliner · Scena principală"), ("Sunday", "Closing night", "Duminică", "Seara de închidere")]),
            S("pricing", "Tickets", "Bilete", [("Day pass", "One day", "Abonament o zi", "O zi", "290 lei"), ("Weekend", "All three days", "Weekend", "Toate cele trei zile", "590 lei"), ("VIP", "Lounge, fast lane", "VIP", "Lounge, acces rapid", "1.190 lei")]),
            S("faq", "Good to know", "Bine de știut", [("Is there camping?", "Yes, with showers and lockers.", "Există camping?", "Da, cu dușuri și dulapuri.")]),
        ],
    },
    "gaming": {
        "brand": ("RIFTBOUND", "RIFTBOUND"),
        "nav": (["Game", "Heroes", "News", "Play"], ["Jocul", "Eroi", "Noutăți", "Joacă"]),
        "hero": (("Enter the Rift", "A free-to-play tactical arena. Season 4 out now.", "Play free", "Watch trailer"),
                 ("Intră în Rift", "Arenă tactică gratuită. Sezonul 4 disponibil acum.", "Joacă gratuit", "Vezi trailerul")),
        "sections": [
            S("gallery", "Heroes", "Eroi", [("Vex · Assassin", "", "Vex · Asasin", ""), ("Brann · Tank", "", "Brann · Tanc", ""), ("Lyra · Support", "", "Lyra · Suport", "")]),
            S("articles", "Latest news", "Noutăți", [("Season 4 patch notes", "Update", "Notele sezonului 4", "Actualizare"), ("World finals in Bucharest", "Esports", "Finala mondială la București", "Esports")]),
            S("stats", "Community", "Comunitate", [("12M", "players", "12 mil.", "jucători"), ("140", "countries", "140", "de țări"), ("4.7", "store rating", "4,7", "rating")]),
        ],
    },
    "automotive_mobility": {
        "brand": ("Auto Prestige", "Auto Prestige"),
        "nav": (["New cars", "Used", "Service", "Contact"], ["Mașini noi", "Rulate", "Service", "Contact"]),
        "hero": (("Drive home something exceptional", "New and certified pre-owned cars with a 2-year warranty.", "Browse cars", "Book a test drive"),
                 ("Pleacă acasă cu ceva excepțional", "Mașini noi și rulate certificate, cu garanție 2 ani.", "Vezi mașinile", "Programează un test drive")),
        "sections": [
            S("products", "In stock", "În stoc", [("Sedan GT", "2026 · 4,200 km", "Sedan GT", "2026 · 4.200 km", "€42,900"), ("SUV Hybrid", "2025 · 18,000 km", "SUV Hibrid", "2025 · 18.000 km", "€36,500"), ("Coupé S", "2024 · 22,000 km", "Coupé S", "2024 · 22.000 km", "€51,000")]),
            S("services", "Service centre", "Service", [("Maintenance", "Fixed-price packages", "Revizii", "Pachete la preț fix"), ("Tyres", "Storage and fitting", "Anvelope", "Depozitare și montaj"), ("Bodywork", "Insurance claims handled", "Tinichigerie", "Ne ocupăm de dosarul de daună")]),
            S("booking", "Book a test drive", "Programează un test drive", [("Model", "", "Model", ""), ("Date", "", "Data", ""), ("Phone", "", "Telefon", "")]),
        ],
    },
    "eco_agri_energy": {
        "brand": ("Ferma Valea Verde", "Ferma Valea Verde"),
        "nav": (["Our farm", "Shop", "Visit", "Subscribe"], ["Ferma", "Magazin", "Vizite", "Abonament"]),
        "hero": (("From our fields to your table", "Organic vegetables, cheese and honey, delivered weekly.", "Order a weekly box", "Visit the farm"),
                 ("De pe câmpul nostru pe masa ta", "Legume, brânzeturi și miere bio, livrate săptămânal.", "Comandă coșul săptămânal", "Vizitează ferma")),
        "sections": [
            S("products", "Weekly boxes", "Coșuri săptămânale", [("Vegetable box", "6–8 seasonal items", "Coș de legume", "6–8 produse de sezon", "95 lei"), ("Family box", "Veg, eggs, cheese", "Coș de familie", "Legume, ouă, brânză", "160 lei"), ("Honey", "Acacia, 500 g", "Miere", "Salcâm, 500 g", "45 lei")]),
            S("stats", "Our farm", "Ferma noastră", [("40 ha", "certified organic", "40 ha", "certificate bio"), ("3", "generations", "3", "generații"), ("0", "pesticides", "0", "pesticide")]),
            S("steps", "How the box works", "Cum funcționează coșul", [("Choose", "Pick your box", "Alegi", "Alegi coșul"), ("We harvest", "On Thursday morning", "Recoltăm", "Joi dimineața"), ("Delivered", "Friday, to your door", "Livrăm", "Vineri, la ușa ta")]),
        ],
    },
    "events_wedding": {
        "brand": ("Clara Events", "Clara Events"),
        "nav": (["Weddings", "Venues", "Portfolio", "Enquire"], ["Nunți", "Locații", "Portofoliu", "Contact"]),
        "hero": (("Your day, beautifully planned", "Full planning and design for weddings in Transylvania and Cyprus.", "Check your date", "View portfolio"),
                 ("Ziua voastră, planificată frumos", "Planificare și design complet pentru nunți în Transilvania și Cipru.", "Verifică data", "Vezi portofoliul")),
        "sections": [
            S("gallery", "Recent celebrations", "Evenimente recente", [("Castle wedding", "", "Nuntă la castel", ""), ("Vineyard dinner", "", "Cină în podgorie", ""), ("Seaside ceremony", "", "Ceremonie la mare", "")]),
            S("pricing", "Packages", "Pachete", [("Day coordination", "We run the day", "Coordonare", "Ne ocupăm de ziua nunții", "€900"), ("Partial planning", "From 6 months out", "Planificare parțială", "Cu 6 luni înainte", "€2,400"), ("Full planning", "Design and planning", "Planificare completă", "Design și organizare", "€4,800")]),
            S("testimonials", "Couples say", "Ce spun mirii", [("We didn't worry about a single thing all day.", "Ioana & Matei", "N-am avut nicio grijă toată ziua.", "Ioana și Matei")]),
        ],
    },
    "social_community": {
        "brand": ("Gather", "Gather"),
        "nav": (["Features", "Communities", "Safety", "Download"], ["Funcții", "Comunități", "Siguranță", "Descarcă"]),
        "hero": (("Find your people, nearby", "Local groups, events and chats, without the noise.", "Download free", "Explore groups"),
                 ("Găsește-ți oamenii, aproape de tine", "Grupuri, evenimente și discuții locale, fără zgomot.", "Descarcă gratuit", "Explorează grupuri")),
        "sections": [
            S("services", "Features", "Funcții", [("Groups", "Hobbies, neighbourhoods, clubs", "Grupuri", "Hobby-uri, cartiere, cluburi"), ("Events", "RSVP and reminders", "Evenimente", "Confirmări și remindere"), ("Private chat", "End-to-end encrypted", "Chat privat", "Criptat end-to-end")]),
            S("stats", "Community", "Comunitate", [("2M", "members", "2 mil.", "membri"), ("85k", "groups", "85k", "grupuri"), ("4.8", "rating", "4,8", "rating")]),
            S("testimonials", "Members say", "Ce spun membrii", [("I moved to a new city and found my running club in a day.", "Alex", "M-am mutat în alt oraș și mi-am găsit clubul de alergare într-o zi.", "Alex")]),
        ],
    },
    "pets": {
        "brand": ("PawPal", "PawPal"),
        "nav": (["Services", "Shop", "Vets", "Book"], ["Servicii", "Magazin", "Veterinari", "Programare"]),
        "hero": (("Happy pets, happier humans", "Grooming, vet care and healthy food, all in one place.", "Book grooming", "Shop food"),
                 ("Animăluțe fericite, stăpâni și mai fericiți", "Toaletaj, îngrijire veterinară și hrană sănătoasă, într-un singur loc.", "Programează toaletajul", "Cumpără hrană")),
        "sections": [
            S("services", "Services", "Servicii", [("Grooming", "Bath, cut, nails", "Toaletaj", "Baie, tuns, unghii"), ("Vet clinic", "Check-ups and vaccines", "Cabinet veterinar", "Consult și vaccinuri"), ("Daycare", "Play and walks", "Grădiniță", "Joacă și plimbări")]),
            S("products", "Popular in the shop", "Populare în magazin", [("Grain-free kibble", "2 kg", "Hrană fără cereale", "2 kg", "89 lei"), ("Rope toy", "Durable", "Jucărie din frânghie", "Rezistentă", "25 lei"), ("Calming bed", "M / L", "Pătuț liniștitor", "M / L", "149 lei")]),
            S("testimonials", "Pet parents say", "Ce spun stăpânii", [("Bruno actually pulls me toward the door.", "Ana & Bruno", "Bruno chiar mă trage spre ușă.", "Ana și Bruno")]),
        ],
    },
    "florist_garden": {
        "brand": ("Floraria Iris", "Florăria Iris"),
        "nav": (["Bouquets", "Plants", "Weddings", "Delivery"], ["Buchete", "Plante", "Nunți", "Livrare"]),
        "hero": (("Flowers that say it for you", "Seasonal bouquets delivered the same day in Cluj.", "Order a bouquet", "Shop plants"),
                 ("Flori care spun totul în locul tău", "Buchete de sezon livrate în aceeași zi în Cluj.", "Comandă un buchet", "Vezi plantele")),
        "sections": [
            S("products", "Seasonal bouquets", "Buchete de sezon", [("Garden roses", "Medium", "Trandafiri de grădină", "Mediu", "180 lei"), ("Wild meadow", "Large", "Pajiște", "Mare", "240 lei"), ("Peony dream", "In season", "Bujori", "În sezon", "290 lei")]),
            S("services", "Occasions", "Ocazii", [("Birthdays", "", "Zile de naștere", ""), ("Weddings", "", "Nunți", ""), ("Sympathy", "", "Condoleanțe", "")]),
            S("steps", "Same-day delivery", "Livrare în aceeași zi", [("Order by 2 pm", "", "Comanzi până la 14", ""), ("We arrange", "", "Aranjăm", ""), ("Delivered by 7 pm", "", "Livrăm până la 19", "")]),
        ],
    },
}
