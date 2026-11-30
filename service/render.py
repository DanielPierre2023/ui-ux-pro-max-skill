"""
Renders a direction + category content into a self-contained landing page
(HTML + CSS, no JS dependencies), plus CSS tokens and a Tailwind theme.

Every design dimension of a direction changes the output:
hero layout, nav, shape (radii), surface (border/shadow/tonal/outline),
type treatment (case, weight, tracking, scale), density, button style,
motion and color mode. Images are abstract placeholders tinted from the
palette; the direction's photo brief is shown on each placeholder.
"""

import html
import re

from service.content import CONTENT
from service.palettes import FONT_WEIGHTS

CONDENSED = {"Bebas Neue", "Anton", "Oswald", "Barlow Condensed", "Rajdhani"}


def _heading_type(d):
    """Respect what the heading font can do: single-weight fonts stay at 400 (no faux bold),
    condensed display faces never get negative tracking."""
    t = dict(d["type_tokens"])
    head = d["typography"]["heading"]
    if FONT_WEIGHTS.get(head) == "400":
        t["weight"] = 400
    if head in CONDENSED and t["tracking"].startswith("-"):
        t["tracking"] = "0.01em"
    return t

E = html.escape


def _rgba(hex_, a):
    h = hex_.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return f"rgba({r},{g},{b},{a})"


def tokens_css(d):
    c, t, s, sp = d["colors"], _heading_type(d), d["shape_tokens"], d["spacing_tokens"]
    ty = d["typography"]
    lines = [":root {"]
    for k in ("primary", "on_primary", "secondary", "on_secondary", "accent", "on_accent", "background",
              "foreground", "card", "card_foreground", "muted", "muted_foreground", "border", "destructive",
              "on_destructive", "ring"):
        lines.append(f"  --color-{k.replace('_', '-')}: {c[k]};")
    lines += [
        f"  --font-heading: '{ty['heading']}', {'serif' if ty['category'].startswith('Serif') else 'sans-serif'};",
        f"  --font-body: '{ty['body']}', {'serif' if ty['category'].endswith('Serif') else 'sans-serif'};",
        f"  --heading-weight: {t['weight']};", f"  --heading-tracking: {t['tracking']};",
        f"  --heading-case: {t['case']};", f"  --type-scale: {t['scale']};",
        f"  --radius-card: {s['card']};", f"  --radius-button: {s['button']};",
        f"  --radius-input: {s['input']};", f"  --radius-image: {s['image']};",
        f"  --space-section: {sp['section']};", f"  --space-gap: {sp['gap']};",
        "}",
    ]
    return "\n".join(lines)


def tailwind_theme(d):
    c, s, ty = d["colors"], d["shape_tokens"], d["typography"]
    cols = ", ".join(f"'{k.replace('_', '-')}': '{c[k]}'" for k in (
        "primary", "on_primary", "secondary", "accent", "background", "foreground", "card", "muted", "muted_foreground", "border"))
    return ("theme: { extend: {\n"
            f"  colors: {{ {cols} }},\n"
            f"  fontFamily: {{ heading: ['{ty['heading']}'], body: ['{ty['body']}'] }},\n"
            f"  borderRadius: {{ card: '{s['card']}', button: '{s['button']}', input: '{s['input']}', image: '{s['image']}' }},\n"
            f"  spacing: {{ section: '{d['spacing_tokens']['section']}' }}\n"
            "} }")


def _css(d):
    L, c = d["layout"], d["colors"]
    dark = d["mode"] == "dark"
    sh = "0 1px 2px rgba(0,0,0,.25), 0 12px 32px rgba(0,0,0,.35)" if dark else "0 1px 2px rgba(15,23,42,.05), 0 10px 30px rgba(15,23,42,.08)"
    surface = {
        "border": "border:1px solid var(--color-border);",
        "shadow": f"border:1px solid {'var(--color-border)' if dark else 'transparent'};box-shadow:{sh};",
        "tonal": "background:var(--color-muted);border:0;",
        "outline": "border:2px solid var(--color-foreground);box-shadow:5px 5px 0 var(--color-foreground);",
    }[L["surface"]]
    button = {
        "solid": "background:var(--color-primary);color:var(--color-on-primary);border:2px solid var(--color-primary);",
        "outline": "background:transparent;color:var(--color-foreground);border:2px solid var(--color-foreground);",
        "underline": "background:transparent;color:var(--color-foreground);border:0;border-bottom:2px solid var(--color-accent);border-radius:0 !important;padding-inline:0 !important;text-transform:uppercase;letter-spacing:.12em;font-size:.82rem;",
    }[L["button"]]
    motion = {
        "none": "",
        "subtle": ".card,.btn{transition:transform .2s ease,box-shadow .2s ease}.card:hover{transform:translateY(-2px)}",
        "expressive": ".card,.btn,.ph{transition:transform .35s cubic-bezier(.2,.8,.2,1)}.card:hover{transform:translateY(-6px) rotate(-.4deg)}.btn:hover{transform:scale(1.04)}.ph:hover{transform:scale(1.02)}"
                      "@keyframes rise{from{opacity:0;transform:translateY(18px)}to{opacity:1;transform:none}}.hero>*{animation:rise .7s cubic-bezier(.2,.8,.2,1) both}",
    }[L["motion"]]
    return f"""{tokens_css(d)}
*{{box-sizing:border-box}}html{{-webkit-text-size-adjust:100%}}
body{{margin:0;background:var(--color-background);color:var(--color-foreground);font:400 17px/1.6 var(--font-body)}}
h1,h2,h3{{font-family:var(--font-heading);font-weight:var(--heading-weight);letter-spacing:var(--heading-tracking);text-transform:var(--heading-case);line-height:1.08;margin:0 0 .5em}}
h1{{font-size:clamp(2.2rem,calc(1rem * var(--type-scale) * var(--type-scale) * var(--type-scale) * var(--type-scale) * 1.6),5.2rem)}}
h2{{font-size:clamp(1.6rem,calc(1rem * var(--type-scale) * var(--type-scale) * 1.3),3rem)}}
h3{{font-size:1.15rem;line-height:1.3}}
p{{margin:0 0 1em}}.muted{{color:var(--color-muted-foreground)}}
a{{color:inherit}}
.wrap{{max-width:1180px;margin:0 auto;padding:0 24px}}
section{{padding:var(--space-section) 0}}
.eyebrow{{font-size:.78rem;letter-spacing:.14em;text-transform:uppercase;color:var(--color-muted-foreground);margin-bottom:12px;display:block}}
.btn{{display:inline-flex;align-items:center;gap:8px;min-height:46px;padding:12px 22px;border-radius:var(--radius-button);font-weight:600;text-decoration:none;cursor:pointer;font-family:var(--font-body);{button}}}
.btn.alt{{background:transparent;color:var(--color-foreground);border:2px solid var(--color-border);}}
.btn:focus-visible,a:focus-visible{{outline:3px solid var(--color-ring);outline-offset:3px}}
.actions{{display:flex;flex-wrap:wrap;gap:14px;align-items:center;margin-top:28px}}
.card{{background:var(--color-card);color:var(--color-card-foreground);border-radius:var(--radius-card);padding:26px;{surface}}}
.grid{{display:grid;gap:var(--space-gap)}}
.g2{{grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr))}}
.g3{{grid-template-columns:repeat(auto-fit,minmax(min(100%,260px),1fr))}}
.g4{{grid-template-columns:repeat(auto-fit,minmax(min(100%,220px),1fr))}}
.ph{{position:relative;border-radius:var(--radius-image);overflow:hidden;min-height:220px;background:
 radial-gradient(120% 90% at 15% 20%,{_rgba(c['accent'],.85)},transparent 55%),
 radial-gradient(90% 120% at 90% 80%,{_rgba(c['primary'],.95)},transparent 60%),
 linear-gradient(135deg,{c['secondary']},{c['primary']})}}
.ph span{{position:absolute;left:14px;bottom:12px;right:14px;font-size:.72rem;letter-spacing:.06em;color:#fff;text-shadow:0 1px 3px rgba(0,0,0,.6);text-transform:uppercase}}
.rule{{border:0;border-top:1px solid var(--color-border);margin:0}}
/* nav */
header{{position:relative;z-index:2}}
.nav{{display:flex;align-items:center;justify-content:space-between;gap:20px;padding:18px 0}}
.nav .logo{{font-family:var(--font-heading);font-weight:var(--heading-weight);font-size:1.25rem;letter-spacing:var(--heading-tracking);text-transform:var(--heading-case);text-decoration:none}}
.nav ul{{display:flex;gap:26px;list-style:none;margin:0;padding:0;font-size:.95rem}}
.nav ul a{{text-decoration:none}}
.nav.centered{{flex-direction:column;gap:10px;padding:22px 0 14px}}
.nav.centered .logo{{font-size:2rem}}
.nav.pill{{margin-top:16px;padding:10px 12px 10px 22px;border-radius:999px;background:var(--color-card);{surface}}}
.nav .menu{{font-size:.85rem;letter-spacing:.12em;text-transform:uppercase}}
@media(max-width:760px){{.nav ul{{display:none}}}}
/* heroes */
.hero{{padding:calc(var(--space-section) * .8) 0}}
.hero-split{{display:grid;grid-template-columns:1.05fr 1fr;gap:48px;align-items:center}}
.hero-split .ph{{min-height:460px}}
.hero-full{{position:relative;min-height:620px;display:flex;align-items:flex-end;padding:0;color:#fff}}
.hero-full .ph{{position:absolute;inset:0;border-radius:0}}
.hero-full .ph::after{{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.05),rgba(0,0,0,.72))}}
.hero-full .inner{{position:relative;padding:0 0 72px;max-width:760px}}
.hero-full .btn.alt{{color:#fff;border-color:rgba(255,255,255,.7)}}
.hero-full .btn:not(.alt){{{"color:#fff;border-color:#fff;" if d["layout"]["button"] in ("outline", "underline") else ""}}}
.hero-full .eyebrow{{color:rgba(255,255,255,.85)}}
.hero-statement{{text-align:center;max-width:900px;margin:0 auto}}
.hero-statement .actions{{justify-content:center}}
.facts{{display:flex;justify-content:center;flex-wrap:wrap;gap:36px;margin-top:48px;font-size:.92rem}}
.masthead-top{{text-align:center;padding:10px 0 18px}}
.masthead-top .title{{font-family:var(--font-heading);font-size:clamp(2.4rem,7vw,5.6rem);font-weight:700;letter-spacing:-.02em;line-height:1}}
.masthead-meta{{display:flex;justify-content:space-between;font-size:.8rem;padding:8px 0;border-top:3px double var(--color-foreground);border-bottom:1px solid var(--color-foreground);text-transform:uppercase;letter-spacing:.1em}}
.masthead-grid{{display:grid;grid-template-columns:2fr 1fr;gap:32px;padding-top:28px}}
.masthead-grid .side article{{padding:14px 0;border-bottom:1px solid var(--color-border)}}
.bento{{display:grid;grid-template-columns:repeat(4,1fr);grid-auto-rows:170px;gap:var(--space-gap)}}
.bento .b-main{{grid-column:span 2;grid-row:span 2;display:flex;flex-direction:column;justify-content:flex-end}}
.bento .b-img{{grid-column:span 2;grid-row:span 1}}
.bento .ph{{min-height:0;height:100%}}
.bento .b-stat strong{{font-family:var(--font-heading);font-size:2.4rem;display:block;line-height:1}}
.bento .b-cta{{background:var(--color-primary);color:var(--color-on-primary);display:flex;flex-direction:column;justify-content:space-between}}
.bento .b-cta .btn{{background:var(--color-on-primary);color:var(--color-primary);border-color:var(--color-on-primary)}}
.showcase{{text-align:center}}
.showcase .actions{{justify-content:center}}
.device{{margin:44px auto 0;max-width:920px;border-radius:var(--radius-card);overflow:hidden;background:var(--color-card);{surface}padding:0}}
.device .bar{{display:flex;gap:6px;padding:12px 14px;border-bottom:1px solid var(--color-border)}}
.device .bar i{{width:10px;height:10px;border-radius:50%;background:var(--color-muted)}}
.device .body{{display:grid;grid-template-columns:200px 1fr;min-height:300px}}
.device .side{{background:var(--color-muted);padding:18px}}
.device .side b{{display:block;height:10px;border-radius:6px;background:var(--color-border);margin:12px 0}}
.device .main{{padding:22px;display:grid;grid-template-columns:repeat(3,1fr);gap:14px;align-content:start}}
.device .main div{{height:90px;border-radius:calc(var(--radius-card) / 2);background:var(--color-muted)}}
.device .main div:first-child{{grid-column:span 3;height:120px;background:linear-gradient(90deg,{_rgba(c['primary'],.9)},{_rgba(c['accent'],.8)})}}
.oversized h1{{font-size:clamp(3rem,10vw,9.5rem);line-height:.92;margin-bottom:.3em}}
.oversized .strip{{display:grid;grid-template-columns:2fr 1fr 1fr;gap:var(--space-gap);margin-top:40px}}
@media(max-width:860px){{.hero-split,.masthead-grid{{grid-template-columns:1fr}}.bento{{grid-template-columns:1fr 1fr}}.bento .b-main{{grid-column:span 2}}.device .body{{grid-template-columns:1fr}}.device .side{{display:none}}.oversized .strip{{grid-template-columns:1fr}}}}
/* sections */
.sec-head{{display:flex;justify-content:space-between;align-items:end;gap:20px;margin-bottom:32px}}
.alt-bg{{background:var(--color-muted)}}
.alt-bg .card{{background:var(--color-card)}}
.price{{font-family:var(--font-heading);font-size:1.9rem;font-weight:var(--heading-weight);margin:10px 0}}
.menu-row{{display:flex;justify-content:space-between;gap:18px;padding:16px 0;border-bottom:1px dashed var(--color-border)}}
.menu-row strong{{font-family:var(--font-heading)}}
.stat strong{{display:block;font-family:var(--font-heading);font-size:clamp(2.2rem,5vw,3.6rem);line-height:1;color:var(--color-primary)}}
.quote{{font-family:var(--font-heading);font-size:clamp(1.4rem,3vw,2.2rem);line-height:1.3;max-width:880px}}
.avatar{{width:72px;height:72px;border-radius:50%;margin-bottom:14px;background:linear-gradient(135deg,{c['accent']},{c['primary']})}}
.step-n{{display:inline-grid;place-items:center;width:40px;height:40px;border-radius:var(--radius-button);background:var(--color-accent);color:var(--color-on-accent);font-weight:700;margin-bottom:12px}}
.logos{{display:flex;flex-wrap:wrap;gap:40px;justify-content:center;opacity:.75;font-family:var(--font-heading);font-size:1.2rem}}
details{{border-bottom:1px solid var(--color-border);padding:16px 0}}summary{{cursor:pointer;font-weight:600}}
form.card{{display:grid;gap:14px;max-width:640px}}
label{{font-size:.9rem;font-weight:600}}
input{{width:100%;min-height:46px;margin-top:6px;padding:10px 14px;border-radius:var(--radius-input);border:1px solid var(--color-border);background:var(--color-background);color:var(--color-foreground);font:inherit}}
.cta-band{{background:var(--color-primary);color:var(--color-on-primary);border-radius:var(--radius-card);padding:56px;display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:24px}}
.cta-band .btn{{background:var(--color-on-primary);color:var(--color-primary);border-color:var(--color-on-primary)}}
footer{{padding:48px 0;border-top:1px solid var(--color-border);font-size:.9rem}}
footer .cols{{display:flex;flex-wrap:wrap;justify-content:space-between;gap:24px}}
@media(prefers-reduced-motion:no-preference){{{motion}}}
"""


def _t(pair, lang):
    return pair[1] if lang == "ro" else pair[0]


def _item(it, lang):
    a, b = (it[2], it[3]) if lang == "ro" else (it[0], it[1])
    return a, b, (it[4] if len(it) > 4 else None)


def _ph(label):
    return f'<div class="ph" role="img" aria-label="{E(label)}"><span>{E(label)}</span></div>'


def _nav(kind, brand, links, cta):
    lis = "".join(f'<li><a href="#">{E(x)}</a></li>' for x in links)
    logo = f'<a class="logo" href="#">{E(brand)}</a>'
    btn = f'<a class="btn" href="#">{E(cta)}</a>'
    if kind == "centered":
        return f'<nav class="nav centered" aria-label="Main">{logo}<ul>{lis}</ul></nav><hr class="rule">'
    if kind == "minimal":
        return f'<nav class="nav" aria-label="Main">{logo}<div style="display:flex;gap:18px;align-items:center"><span class="menu">Menu ☰</span>{btn}</div></nav>'
    cls = "nav pill" if kind == "pill" else "nav"
    return f'<nav class="{cls}" aria-label="Main">{logo}<ul>{lis}</ul>{btn}</nav>'


def _hero(d, data, lang):
    h, sub, cta, cta2 = _t(data["hero"], lang)
    brand = _t(data["brand"], lang)
    img = d["imagery"]
    actions = f'<div class="actions"><a class="btn" href="#">{E(cta)}</a><a class="btn alt" href="#">{E(cta2)}</a></div>'
    kind = d["layout"]["hero"]
    first = data["sections"][0]
    if kind == "split":
        return f'<section class="hero"><div class="wrap hero-split"><div><span class="eyebrow">{E(brand)}</span><h1>{E(h)}</h1><p class="muted" style="font-size:1.15rem">{E(sub)}</p>{actions}</div>{_ph(img)}</div></section>'
    if kind == "fullbleed":
        return f'<section class="hero hero-full">{_ph(img)}<div class="wrap"><div class="inner"><span class="eyebrow">{E(brand)}</span><h1>{E(h)}</h1><p style="font-size:1.15rem;opacity:.92">{E(sub)}</p>{actions}</div></div></section>'
    if kind == "statement":
        facts = "".join(f'<div><strong>{E(_item(it, lang)[0])}</strong><br><span class="muted">{E(_item(it, lang)[1])}</span></div>'
                        for it in first["items"][:3])
        return f'<section class="hero"><div class="wrap hero-statement"><span class="eyebrow">{E(brand)}</span><h1>{E(h)}</h1><p class="muted" style="font-size:1.2rem">{E(sub)}</p>{actions}<div class="facts">{facts}</div></div></section>'
    if kind == "masthead":
        side = "".join(f'<article><h3>{E(_item(it, lang)[0])}</h3><span class="muted">{E(_item(it, lang)[1])}</span></article>'
                       for it in first["items"][:3])
        return (f'<section class="hero" style="padding-top:8px"><div class="wrap"><div class="masthead-grid"><div>{_ph(img)}'
                f'<h1 style="margin-top:20px;font-size:clamp(2rem,4vw,3.4rem)">{E(h)}</h1><p class="muted">{E(sub)}</p>{actions}</div>'
                f'<div class="side">{side}</div></div></div></section>')
    if kind == "bento":
        stats = next((s for s in data["sections"] if s["type"] == "stats"), None)
        if stats:
            big, small, _ = _item(stats["items"][0], lang)
            tile = f'<div class="card b-stat"><strong>{E(big)}</strong><span class="muted">{E(small)}</span></div>'
        else:
            a, b, x = _item(first["items"][0], lang)
            tile = (f'<div class="card b-stat"><span class="eyebrow">{E(_t((first["title"]["en"], first["title"]["ro"]), lang))}</span>'
                    f'<h3 style="margin:0">{E(a)}</h3><span class="muted">{E(x or b)}</span></div>')
        return (f'<section class="hero"><div class="wrap bento">'
                f'<div class="card b-main"><span class="eyebrow">{E(brand)}</span><h1 style="font-size:clamp(2rem,4vw,3.6rem)">{E(h)}</h1><p class="muted">{E(sub)}</p></div>'
                f'<div class="b-img">{_ph(img)}</div>{tile}'
                f'<div class="card b-cta"><strong style="font-family:var(--font-heading);font-size:1.25rem">{E(cta2)}</strong><a class="btn" href="#">{E(cta)}</a></div>'
                f'</div></section>')
    if kind == "showcase":
        return (f'<section class="hero"><div class="wrap showcase"><span class="eyebrow">{E(brand)}</span><h1 style="max-width:900px;margin-inline:auto">{E(h)}</h1>'
                f'<p class="muted" style="font-size:1.15rem;max-width:640px;margin-inline:auto">{E(sub)}</p>{actions}'
                f'<div class="device" aria-hidden="true"><div class="bar"><i></i><i></i><i></i></div><div class="body"><div class="side"><b></b><b></b><b></b><b></b></div>'
                f'<div class="main"><div></div><div></div><div></div><div></div></div></div></div></div></section>')
    # oversized
    return (f'<section class="hero"><div class="wrap oversized"><span class="eyebrow">{E(brand)}</span><h1>{E(h)}</h1>'
            f'<div class="grid g2" style="align-items:end"><p class="muted" style="font-size:1.2rem;margin:0">{E(sub)}</p>{actions}</div>'
            f'<div class="strip">{_ph(img)}{_ph(img)}{_ph(img)}</div></div></section>')


def _section(sec, lang, idx):
    title = _t((sec["title"]["en"], sec["title"]["ro"]), lang)
    items = [_item(it, lang) for it in sec["items"]]
    kind = sec["type"]
    bg = ' class="alt-bg"' if idx % 2 == 1 else ""
    head = f'<div class="sec-head"><h2>{E(title)}</h2></div>'
    if kind in ("services", "steps"):
        cards = "".join(
            f'<div class="card">{f"<span class=step-n>{n + 1}</span>" if kind == "steps" else ""}<h3>{E(a)}</h3>{f"<p class=muted>{E(b)}</p>" if b else ""}</div>'
            for n, (a, b, _) in enumerate(items))
        body = f'<div class="grid {"g4" if len(items) >= 4 else "g3"}">{cards}</div>'
    elif kind == "menu":
        body = "".join(f'<div class="menu-row"><div><strong>{E(a)}</strong><br><span class="muted">{E(b)}</span></div><strong>{E(x or "")}</strong></div>' for a, b, x in items)
        body = f'<div style="max-width:820px">{body}</div>'
    elif kind == "pricing":
        body = '<div class="grid g3">' + "".join(
            f'<div class="card"><h3>{E(a)}</h3><div class="price">{E(x or "")}</div><p class="muted">{E(b)}</p><a class="btn" href="#">{"Alege" if lang == "ro" else "Choose"}</a></div>'
            for a, b, x in items) + "</div>"
    elif kind == "products":
        body = '<div class="grid g3">' + "".join(
            f'<div class="card" style="padding:14px">{_ph(a)}<div style="padding:14px 6px 4px;display:flex;justify-content:space-between;gap:12px"><div><h3 style="margin:0">{E(a)}</h3><span class="muted">{E(b)}</span></div><strong>{E(x or "")}</strong></div></div>'
            for a, b, x in items) + "</div>"
    elif kind == "team":
        body = '<div class="grid g3">' + "".join(
            f'<div class="card"><div class="avatar" aria-hidden="true"></div><h3>{E(a)}</h3><span class="muted">{E(b)}</span></div>' for a, b, _ in items) + "</div>"
    elif kind == "testimonials":
        a, b, _ = items[0]
        body = f'<figure style="margin:0"><blockquote class="quote" style="margin:0">“{E(a)}”</blockquote><figcaption class="muted" style="margin-top:18px">— {E(b)}</figcaption></figure>'
    elif kind == "stats":
        body = '<div class="grid g3">' + "".join(f'<div class="stat"><strong>{E(a)}</strong><span class="muted">{E(b)}</span></div>' for a, b, _ in items) + "</div>"
    elif kind == "gallery":
        body = '<div class="grid g3">' + "".join(_ph(a) for a, _, _ in items) + "</div>"
    elif kind == "articles":
        body = '<div class="grid g4">' + "".join(
            f'<article class="card" style="padding:0;overflow:hidden">{_ph(b)}<div style="padding:18px"><span class="eyebrow">{E(b)}</span><h3>{E(a)}</h3></div></article>' for a, b, _ in items) + "</div>"
    elif kind == "faq":
        body = "".join(f"<details><summary>{E(a)}</summary><p class='muted' style='margin:10px 0 0'>{E(b)}</p></details>" for a, b, _ in items)
        body = f'<div style="max-width:820px">{body}</div>'
    elif kind == "hours":
        addr = _t(sec.get("address", ("", "")), lang)
        rows = "".join(f'<div class="menu-row"><span>{E(a)}</span><strong>{E(b)}</strong></div>' for a, b, _ in items)
        body = f'<div class="grid g2"><div>{rows}<p style="margin-top:18px"><strong>{E(addr)}</strong></p></div>{_ph(addr)}</div>'
    elif kind == "booking":
        fields = "".join(f'<label>{E(a)}<input type="text" name="f{n}" autocomplete="off"></label>' for n, (a, _, _) in enumerate(items))
        send = "Trimite" if lang == "ro" else "Send"
        body = f'<form class="card" action="#" method="get">{fields}<button class="btn" type="button">{send}</button></form>'
    elif kind == "logos":
        body = '<div class="logos">' + "".join(f"<span>{E(a)}</span>" for a, _, _ in items) + "</div>"
    else:
        body = ""
    return f'<section{bg}><div class="wrap">{head}{body}</div></section>'


def render_page(d, family_id, lang="en", project_name=None):
    data = CONTENT[family_id]
    brand = project_name or _t(data["brand"], lang)
    data = dict(data, brand=(brand, brand))
    links = _t(data["nav"], lang)
    _, _, cta, _ = _t(data["hero"], lang)
    ty = d["typography"]
    nav = _nav(d["layout"]["nav"], brand, links, cta)
    if d["layout"]["hero"] == "masthead":
        today = "Luni, 30 noiembrie 2026" if lang == "ro" else "Monday, 30 November 2026"
        nav = (f'<div class="masthead-top"><div class="title">{E(brand)}</div></div>'
               f'<div class="masthead-meta"><span>{today}</span><span>{" · ".join(E(x) for x in links)}</span></div>')
    hero = _hero(d, data, lang)
    secs = "".join(_section(s, lang, i) for i, s in enumerate(data["sections"]))
    band_title = ("Gata să începem?" if lang == "ro" else "Ready when you are")
    cta_band = (f'<section><div class="wrap"><div class="cta-band"><h2 style="margin:0">{E(band_title)}</h2>'
                f'<a class="btn" href="#">{E(cta)}</a></div></div></section>')
    rights = "Toate drepturile rezervate" if lang == "ro" else "All rights reserved"
    footer = (f'<footer><div class="wrap cols"><strong style="font-family:var(--font-heading)">{E(brand)}</strong>'
              f'<span class="muted">{" · ".join(E(x) for x in links)}</span><span class="muted">© 2026 {E(brand)}. {rights}.</span></div></footer>')
    header_wrap = f'<header><div class="wrap">{nav}</div></header>'
    if d["layout"]["hero"] == "fullbleed" and d["layout"]["nav"] != "centered":
        header_wrap = f'<header style="position:absolute;inset:0 0 auto 0;color:#fff"><div class="wrap">{nav}</div></header>'
    title = f"{brand} — {d['name']}"
    return (f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{E(title)}</title><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="stylesheet" href="{E(ty["google_fonts_url"])}">'
            f'<style>{_css(d)}</style></head><body>{header_wrap}<main>{hero}{secs}{cta_band}</main>{footer}</body></html>')


def layout_fingerprint(d, family_id):
    secs = tuple(s["type"] for s in CONTENT[family_id]["sections"])
    L = d["layout"]
    return (L["hero"], L["nav"], L["shape"], L["surface"], L["type"], secs)


RO_HINT = re.compile(r"[ăâîșşțţ]|(?<![a-z])(si|și|pentru|cu|de|la|un|o|în|din|care|mai|sau|vreau|site|firma|firmă)(?![a-z])", re.I)


def detect_lang(text):
    return "ro" if len(RO_HINT.findall(text or "")) >= 2 or re.search(r"[ăâîșşțţ]", text or "") else "en"
