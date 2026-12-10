#!/usr/bin/env python3
"""Generátor webu prvniprace.cz → dist/ (produkce, čisté URL) a preview/ (relativní odkazy)."""
import json, os, re, shutil

SITE = "https://www.prvniprace.cz"
EMAIL = "prvniprace@gmail.com"
FB = "https://www.facebook.com/Prvn%C3%AD-pr%C3%A1ce-110483711772468"
IG = "https://www.instagram.com/prvniprace/"
LI = "https://www.linkedin.com/company/prvn%C3%AD-pr%C3%A1ce/"
OUT = {}

NAV = [("/mentoring/", "Mentoring"), ("/priprava-na-pohovor/", "Příprava na pohovor"), ("/zmena-prace/", "Změna práce"), ("/aplikace/", "Aplikace"),
       ("/nase-sluzby/", "Služby"), ("/cenik/", "Ceník"), ("/o-nas/", "O mně"), ("/kontakt/", "Kontakt")]

LOGO = '''<svg viewBox="0 0 40 40" aria-hidden="true"><circle cx="20" cy="20" r="20" fill="#0b5d73"/><path d="M6 14 Q20 18 34 14" stroke="#fff" stroke-width="1.6" fill="none"/><path d="M20 16v8" stroke="#fff" stroke-width="1.6"/><path d="M10 24h20l-3 5H13z" fill="#fff"/><path d="M6 32q3-2 6 0t6 0 6 0 6 0 6 0" stroke="#e8492a" stroke-width="2" fill="none" stroke-linecap="round"/></svg>'''

ICON = {
 "fb": '<svg viewBox="0 0 24 24"><path d="M13.5 22v-8.2h2.8l.4-3.2h-3.2V8.5c0-.9.3-1.6 1.6-1.6h1.7V4.1c-.3 0-1.3-.1-2.5-.1-2.5 0-4.1 1.5-4.1 4.2v2.4H7.4v3.2h2.8V22h3.3z"/></svg>',
 "ig": '<svg viewBox="0 0 24 24"><path d="M12 7.3A4.7 4.7 0 1 0 12 16.7 4.7 4.7 0 0 0 12 7.3zm0 7.8a3.1 3.1 0 1 1 0-6.2 3.1 3.1 0 0 1 0 6.2zM17 5.9a1.1 1.1 0 1 0 0 2.2 1.1 1.1 0 0 0 0-2.2zM21.9 8c-.1-1.5-.4-2.8-1.5-3.9S18 2.7 16.5 2.6C15 2.5 9 2.5 7.5 2.6 6 2.7 4.7 3 3.6 4.1S2.2 6.5 2.1 8C2 9.5 2 14.5 2.1 16c.1 1.5.4 2.8 1.5 3.9s2.4 1.4 3.9 1.5c1.5.1 7.5.1 9 0 1.5-.1 2.8-.4 3.9-1.5s1.4-2.4 1.5-3.9c.1-1.5.1-6.5 0-8zm-2 9.8a3.2 3.2 0 0 1-1.8 1.8c-1.2.5-4.2.4-5.6.4s-4.4.1-5.6-.4a3.2 3.2 0 0 1-1.8-1.8c-.5-1.2-.4-4.2-.4-5.6s-.1-4.4.4-5.6A3.2 3.2 0 0 1 6.9 4.8c1.2-.5 4.2-.4 5.6-.4s4.4-.1 5.6.4a3.2 3.2 0 0 1 1.8 1.8c.5 1.2.4 4.2.4 5.6s.1 4.4-.4 5.6z"/></svg>',
 "li": '<svg viewBox="0 0 24 24"><path d="M6.9 21H3.3V9h3.6v12zM5.1 7.4a2.1 2.1 0 1 1 0-4.2 2.1 2.1 0 0 1 0 4.2zM21 21h-3.6v-5.8c0-1.4 0-3.2-1.9-3.2s-2.2 1.5-2.2 3.1V21H9.7V9h3.4v1.6h.1c.5-.9 1.7-1.9 3.4-1.9 3.6 0 4.3 2.4 4.3 5.5V21z"/></svg>',
}

ARROW = '<span class="arrow" aria-hidden="true">→</span>'
WAVE = '<svg class="wave" viewBox="0 0 1200 28" preserveAspectRatio="none" aria-hidden="true"><path d="M0 14 Q50 2 100 14 T200 14 T300 14 T400 14 T500 14 T600 14 T700 14 T800 14 T900 14 T1000 14 T1100 14 T1200 14 V28 H0Z" style="fill:var(--bg)"/></svg>'


BANDS = lambda cid: f'''<g clip-path="url(#{cid})"><rect x="0" y="0" width="440" height="400" style="fill:var(--card)"/>
<path d="M40 150 C110 110 170 104 230 104 L262 104 C300 104 318 84 318 40 L318 0 L40 0Z" fill="#6cd8d7"/>
<path d="M40 196 C110 150 170 140 230 140 L262 140 C320 140 352 104 352 50 L352 0 L372 0 L372 60 C372 136 324 176 262 176 L230 176 C170 176 110 190 40 236Z" fill="#5cb6b5"/>
<path d="M40 276 C110 226 170 212 230 212 L262 212 C330 212 372 170 390 110 L410 120 C392 196 338 248 262 248 L230 248 C170 248 110 262 40 316Z" fill="#478e8d"/>
<path d="M40 350 C110 302 170 284 230 284 L262 284 C330 284 384 250 420 200 L430 240 C396 290 334 320 262 320 L230 320 C170 320 110 340 60 400 L40 400Z" fill="#336564"/>
</g>'''

ILL_INTERVIEW = '''<svg class="ill" viewBox="0 0 440 400" role="img" aria-label="Ilustrace: pohovor u stolu, otázka a odpověď">
<defs><clipPath id="ci"><circle cx="220" cy="210" r="176"/></clipPath></defs>
''' + BANDS("ci") + '''
<circle cx="220" cy="210" r="176" fill="none" style="stroke:var(--ink)" stroke-width="3"/>
<rect x="118" y="300" width="204" height="12" rx="3" style="fill:var(--ink)"/><rect x="136" y="312" width="8" height="58" style="fill:var(--ink)"/><rect x="296" y="312" width="8" height="58" style="fill:var(--ink)"/>
<circle cx="132" cy="226" r="20" fill="#f2c7a5"/><path d="M112 222 q20 -34 40 0 q-6 -14 -20 -14 q-14 0 -20 14z" fill="#3b2a20"/><path d="M100 300 q0 -52 32 -52 q32 0 32 52z" style="fill:var(--card);stroke:var(--ink);stroke-width:3"/>
<circle cx="308" cy="222" r="21" fill="#e9b892"/><path d="M287 222 q2 -36 30 -30 q16 6 12 34 l-6 -18 q-16 4 -36 14z" fill="#c99b63"/><path d="M274 300 q0 -54 34 -54 q34 0 34 54z" fill="#e8492a" style="stroke:var(--ink);stroke-width:3"/>
<g><rect x="34" y="70" width="150" height="70" rx="18" style="fill:var(--card);stroke:var(--ink);stroke-width:3"/><path d="M86 140 l-6 20 l22 -20" style="fill:var(--card);stroke:var(--ink);stroke-width:3;stroke-linejoin:round"/><rect x="54" y="92" width="96" height="8" rx="4" fill="#5cb6b5"/><rect x="54" y="110" width="66" height="8" rx="4" fill="#5cb6b5"/></g>
<g><rect x="256" y="46" width="150" height="76" rx="18" fill="#e8492a" style="stroke:var(--ink);stroke-width:3"/><path d="M342 122 l10 22 l-26 -22" fill="#e8492a" style="stroke:var(--ink);stroke-width:3;stroke-linejoin:round"/><text x="331" y="98" text-anchor="middle" font-family="Archivo,Inter,sans-serif" font-weight="800" font-size="40" fill="#fff">?</text></g>
</svg>'''

ILL_MENTOR = '''<svg class="ill" viewBox="0 0 440 400" role="img" aria-label="Ilustrace: mentorka ukazuje cestu přes řeku po kamenech">
<defs><clipPath id="cm"><circle cx="220" cy="210" r="176"/></clipPath></defs>
''' + BANDS("cm") + '''
<circle cx="220" cy="210" r="176" fill="none" style="stroke:var(--ink)" stroke-width="3"/>
<g style="fill:var(--card);stroke:var(--ink);stroke-width:3"><ellipse cx="96" cy="330" rx="44" ry="13"/><ellipse cx="186" cy="282" rx="40" ry="12"/><ellipse cx="268" cy="232" rx="36" ry="11"/><ellipse cx="338" cy="184" rx="32" ry="10"/></g>
<path d="M338 184 V96" style="stroke:var(--ink)" stroke-width="3"/><path d="M338 98 h46 l-12 16 l12 16 h-46z" fill="#e8492a" style="stroke:var(--ink);stroke-width:3;stroke-linejoin:round"/>
<circle cx="186" cy="216" r="15" fill="#f2c7a5"/><path d="M171 214 q15 -26 30 0" fill="#3b2a20"/><path d="M166 282 q0 -52 20 -52 q20 0 20 52z" style="fill:var(--card);stroke:var(--ink);stroke-width:3"/>
<circle cx="96" cy="258" r="16" fill="#e9b892"/><path d="M80 258 q2 -28 22 -24 q12 4 10 26 l-5 -14 q-12 2 -27 12z" fill="#c99b63"/><path d="M74 330 q0 -56 22 -56 q22 0 22 56z" fill="#e8492a" style="stroke:var(--ink);stroke-width:3"/>
<path d="M114 288 L156 262" style="stroke:var(--ink)" stroke-width="5" stroke-linecap="round"/>
</svg>'''

ILL_GALAXY = '''<svg class="ill" viewBox="0 0 440 400" role="img" aria-label="Ilustrace: planeta v barvách První práce s prstencem a hvězdami">
<defs><clipPath id="cg"><circle cx="220" cy="200" r="120"/></clipPath></defs>
<circle cx="220" cy="200" r="186" fill="#1f3f3d"/>
<g fill="#fff"><circle cx="90" cy="110" r="3"/><circle cx="352" cy="96" r="2.5"/><circle cx="380" cy="250" r="3"/><circle cx="70" cy="270" r="2"/><circle cx="140" cy="60" r="2"/><circle cx="300" cy="336" r="2.5"/><path d="M340 140 l4 10 l10 4 l-10 4 l-4 10 l-4 -10 l-10 -4 l10 -4z" fill="#6cd8d7"/></g>
<g transform="translate(20 -4) scale(.92)">''' + BANDS("cg").replace('style="fill:var(--card)"','fill="#e5e8f1"') + '''</g>
<ellipse cx="220" cy="214" rx="190" ry="36" fill="none" stroke="#e8492a" stroke-width="7" transform="rotate(-14 220 214)" stroke-dasharray="560 140" stroke-dashoffset="-60"/>
</svg>'''


# ---------------------------------------------------------------- hra Zvládneš pohovor?
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from game_data import TRACKS
FACE = """<svg class="g-face" viewBox="0 0 120 120" aria-hidden="true"><circle cx="60" cy="60" r="56" fill="#e5e8f1"/><path d="M22 70 q0 -48 38 -48 q38 0 38 48 q-4 -30 -38 -30 q-34 0 -38 30z" fill="#3b2a20"/><circle cx="60" cy="66" r="34" fill="#f0c4a2"/><path d="M26 62 q4 -36 34 -36 q30 0 34 36 q-10 -22 -34 -22 q-24 0 -34 22z" fill="#3b2a20"/>
<path data-brow="l" d="M40 56 l12 -2" stroke="#3b2a20" stroke-width="3.5" stroke-linecap="round"/><path data-brow="r" d="M68 54 l12 2" stroke="#3b2a20" stroke-width="3.5" stroke-linecap="round"/>
<circle cx="46" cy="64" r="3.6" fill="#1b1b1b"/><circle cx="74" cy="64" r="3.6" fill="#1b1b1b"/><rect x="36" y="58" width="20" height="13" rx="5" fill="none" stroke="#1b1b1b" stroke-width="2"/><rect x="64" y="58" width="20" height="13" rx="5" fill="none" stroke="#1b1b1b" stroke-width="2"/><path d="M56 64 h8" stroke="#1b1b1b" stroke-width="2"/>
<path data-mouth d="M50 84 q10 0 20 0" stroke="#7a3b2e" stroke-width="3.5" fill="none" stroke-linecap="round"/><path d="M30 118 q4 -20 30 -20 q26 0 30 20z" fill="#2f6462"/></svg>"""

def game(title="Zvládneš pohovor? Zkus to naostro", lead="Vyber si, kam se hlásíš. Čtyři odpovědi, všechny znějí rozumně, a jen jedna by u personalisty opravdu zabrala. Na každou máš 30 vteřin a body uvidíš až na konci. Jako na skutečném pohovoru."):
    data = [{"id": t["id"], "name": t["name"], "role": t["role"], "desc": t["desc"], "qs": t["qs"]} for t in TRACKS]
    return f'''<section class="band" id="hra"><div class="wrap">
<div class="sec-head reveal"><h2>{title}</h2><p class="lead">{lead}</p></div>
<div class="game reveal" data-game>
<aside class="g-side">
<div class="g-role" data-g="role"><span>Pohovor</span><b>Vyber si pozici</b></div>
<div class="g-face-wrap">{FACE}<p class="g-react" data-g="react">Personalista čeká, až si vybereš.</p></div>
<div class="g-timer" data-g="timerwrap" hidden><div class="g-tbar"><i data-g="timer"></i></div><span data-g="secs">30 s</span></div>
<div class="g-dots" data-g="dots"></div>
</aside>
<div class="g-main" data-g="main" aria-live="polite"></div>
</div>
<script type="application/json" class="g-data">{json.dumps(data, ensure_ascii=False)}</script>
</div></section>'''

# ---------------------------------------------------------------- služby a ceny (z původního ceníku)
SERVICES = [
 dict(key="pohovor", code="3A", name="Příprava na pohovor od A do Z", price="3 000 Kč", url="/priprava-na-pohovor/",
      dur="1 h 30 min online + 30 min konzultace kdykoli do 3 měsíců"),
 dict(key="nanecisto", code="5A", name="Pohovor nanečisto", price="3 000 Kč", url="/priprava-na-pohovor/#pohovor-nanecisto",
      dur="45–60 min pohovor online + 30 min zpětná vazba"),
 dict(key="mentoring", code="–", name="Kariérní mentoring / konzultace", price="2 000 Kč", url="/mentoring/", dur="1 h online"),
 dict(key="vs", code="4A", name="Příprava na ústní pohovor na vysokou školu", price="2 500 Kč", url="/priprava-na-pohovor/#pohovor-na-vysokou-skolu", dur="1 h 30 min online"),
 dict(key="cv", code="1A", name="Tvorba životopisu", price="1 500 Kč", url="/nase-sluzby/#zivotopis", dur="1 h online + 20 min finalizace"),
 dict(key="dopis", code="2A", name="Motivační dopis", price="1 000 Kč", url="/nase-sluzby/#zivotopis", dur="30 min online"),
 dict(key="elearning", code="6A", name="E-learning Studentův průvodce galaxií První práce", price="250 Kč", url="/e-learning/", dur="přístup k online prezentaci"),
 dict(key="seminar", code="7A", name="Seminář pro 3. a 4. ročníky SŠ", price="dohodou", url="/nase-sluzby/#seminar", dur="45 min přednáška osobně nebo online"),
]
PACKAGES = [
 ("5B", "Příprava na pohovor + pohovor nanečisto", "5 500 Kč", "1 h 30 min příprava + 30 min konzultace do 3 měsíců; 45–60 min pohovor nanečisto + 30 min zpětná vazba", True),
 ("7B", "Životopis + příprava na pohovor + pohovor nanečisto", "6 000 Kč", "1 h životopis + 20 min finalizace; 1 h 30 min příprava + 30 min konzultace do 3 měsíců; 45–60 min pohovor nanečisto + 30 min zpětná vazba", True),
 ("6B", "Motivační dopis + příprava na pohovor + pohovor nanečisto", "5 500 Kč", "30 min motivační dopis; 1 h 30 min příprava + 30 min konzultace do 3 měsíců; 45–60 min pohovor nanečisto + 30 min zpětná vazba", False),
 ("8B", "Kompletní balíček: životopis, dopis, příprava i pohovor nanečisto", "8 000 Kč", "1 h 30 min životopis a dopis + 20 min finalizace; 1 h 30 min příprava + 30 min konzultace do 3 měsíců; 45–60 min pohovor nanečisto + 30 min zpětná vazba", True),
 ("2B", "Životopis + příprava na pohovor", "3 500 Kč", "1 h životopis + 20 min finalizace; 1 h 30 min příprava + 30 min konzultace do 3 měsíců", False),
 ("3B", "Motivační dopis + příprava na pohovor", "3 500 Kč", "30 min motivační dopis; 1 h 30 min příprava + 30 min konzultace do 3 měsíců", False),
 ("4B", "Životopis + motivační dopis + příprava na pohovor", "5 000 Kč", "1 h 30 min životopis a dopis + 20 min finalizace; 1 h 30 min příprava + 30 min konzultace do 3 měsíců", False),
 ("1B", "Životopis + motivační dopis", "2 500 Kč", "1 h 30 min tvorba + 20 min finalizace životopisu", False),
]

def price_num(p):
    d = re.sub(r"\D", "", p); return d or None

# ---------------------------------------------------------------- schema.org
ORG = {
 "@type": "ProfessionalService", "@id": SITE + "/#org", "name": "První práce", "url": SITE + "/",
 "logo": SITE + "/assets/img/logo-emblem.png", "image": SITE + "/assets/img/og.png", "email": EMAIL,
 "description": "Kariérní mentoring, příprava na pohovor a pohovor nanečisto online. Pomoc s první i další prací.",
 "founder": {"@id": SITE + "/o-nas/#nela"}, "taxID": "76163806", "priceRange": "250–8 000 Kč",
 "address": {"@type": "PostalAddress", "addressLocality": "Praha", "addressCountry": "CZ"},
 "areaServed": {"@type": "Country", "name": "Česko"},
 "sameAs": [FB, IG, LI], "knowsLanguage": "cs",
 "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Služby První práce", "itemListElement": [
   {"@type": "Offer", "itemOffered": {"@type": "Service", "name": s["name"]}, **({"price": price_num(s["price"]), "priceCurrency": "CZK"} if price_num(s["price"]) else {})} for s in SERVICES]},
}
PERSON = {"@type": "Person", "@id": SITE + "/o-nas/#nela", "name": "Nela Mizera", "honorificSuffix": "MBA",
          "jobTitle": "Kariérní mentorka, zakladatelka První práce", "worksFor": {"@id": SITE + "/#org"}, "url": SITE + "/o-nas/", "image": SITE + "/assets/img/nela-800.jpg", "sameAs": [LI]}

def crumbs_ld(items):
    return {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (u, n) in enumerate(items)]}

def faq_ld(faq):
    return {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub("<[^>]+>", "", a)}} for q, a in faq]}

def service_ld(name, desc, url, price):
    o = {"@type": "Service", "name": name, "description": desc, "provider": {"@id": SITE + "/#org"}, "areaServed": "CZ", "url": SITE + url, "serviceType": name}
    if price: o["offers"] = {"@type": "Offer", "price": price, "priceCurrency": "CZK"}
    return o

# ---------------------------------------------------------------- šablona
def page(path, title, desc, body, ld=(), current=None, ogtype="website"):
    url = SITE + path
    graph = {"@context": "https://schema.org", "@graph": [{"@type": "WebSite", "@id": SITE + "/#web", "url": SITE + "/", "name": "První práce", "inLanguage": "cs", "publisher": {"@id": SITE + "/#org"}}, ORG, PERSON, *ld]}
    nav = "".join(f'<a href="{u}"{' aria-current="page"' if u == current else ""}>{n}</a>' for u, n in NAV)
    html = f'''<!DOCTYPE html>
<html lang="cs">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="claude:search" content="Web služby První práce: kariérní mentoring, příprava na pohovor a pohovor nanečisto online. Moderní vícestránkový web s ilustrací převozníka na laně přes řeku, ceníkem, častými dotazy a poptávkovým formulářem. Podobá se webu kariérního poradce nebo kouče.">
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="theme-color" content="#0b5d73">
<meta property="og:type" content="{ogtype}">
<meta property="og:site_name" content="První práce">
<meta property="og:locale" content="cs_CZ">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/assets/img/og.png">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/assets/img/favicon.png" type="image/png">
<link rel="apple-touch-icon" href="/assets/img/logo.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@100..125,600..800&family=Inter:wght@400;500;600;700&display=swap">
<link rel="stylesheet" href="/assets/css/lenis.css">
<link rel="stylesheet" href="/assets/css/site.css">
<script type="application/ld+json">{json.dumps(graph, ensure_ascii=False)}</script>
</head>
<body>
<a class="sr" href="#obsah">Přeskočit na obsah</a>
<header class="hdr"><div class="wrap">
<a class="logo" href="/" aria-label="První práce – úvod"><img class="em em-c" src="/assets/img/logo-emblem.png" width="72" height="72" alt="První práce – Jsme převozníkem na břeh práce"><img class="em em-w" src="/assets/img/logo-emblem-white.png" width="72" height="72" alt=""></a>
<button type="button" class="burger" aria-label="Menu" aria-expanded="false" aria-controls="nav"><svg width="22" height="22" viewBox="0 0 22 22"><path d="M3 6h16M3 11h16M3 16h16" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg></button>
<nav class="nav" id="nav" aria-label="Hlavní menu">{nav}<a class="btn btn-primary" href="/kontakt/">Objednat</a></nav>
</div></header>
<main id="obsah">
{body}
</main>
<footer class="ftr"><div class="wrap">
<div class="grid">
<div><a href="/" aria-label="První práce – úvod"><img class="emblem" src="/assets/img/logo-emblem-white.png" width="132" height="132" alt="Logo První práce – Jsme převozníkem na břeh práce" loading="lazy"></a>
<p class="small" style="opacity:.85;max-width:34ch">Převoz na břeh práce. Kariérní mentoring a příprava na pohovor online, po celé ČR.</p>
<div class="soc"><a href="{FB}" aria-label="Facebook" rel="noopener">{ICON["fb"]}</a><a href="{IG}" aria-label="Instagram" rel="noopener">{ICON["ig"]}</a><a href="{LI}" aria-label="LinkedIn" rel="noopener">{ICON["li"]}</a></div></div>
<div><h2>Hlavní služby</h2><ul><li><a href="/mentoring/">Kariérní mentoring</a></li><li><a href="/priprava-na-pohovor/">Příprava na pohovor</a></li><li><a href="/priprava-na-pohovor/#pohovor-nanecisto">Pohovor nanečisto</a></li><li><a href="/zmena-prace/">Změna práce a oboru</a></li><li><a href="/priprava-na-pohovor/#pohovor-na-vysokou-skolu">Pohovor na vysokou školu</a></li></ul></div>
<div><h2>Další</h2><ul><li><a href="/nase-sluzby/#zivotopis">Životopis a motivační dopis</a></li><li><a href="/nase-sluzby/#seminar">Semináře pro střední školy</a></li><li><a href="/aplikace/">Aplikace Trenažér pohovorů</a></li><li><a href="/e-learning/">E-learning</a></li><li><a href="/cenik/">Ceník</a></li></ul></div>
<div><h2>Kontakt</h2><ul><li><a href="mailto:{EMAIL}">{EMAIL}</a></li><li>Praha a online po celé ČR</li><li><a href="/o-nas/">O mně</a></li></ul></div>
</div>
<div class="bottom"><span>© První práce · Nela Mizera · IČO 76163806 · Nejsem plátce DPH</span><span>Teams · Google Meet · Skype · WhatsApp</span></div>
</div></footer>
<script src="/assets/js/vendor/gsap.min.js" defer></script>
<script src="/assets/js/vendor/ScrollTrigger.min.js" defer></script>
<script src="/assets/js/vendor/SplitText.min.js" defer></script>
<script src="/assets/js/vendor/lenis.min.js" defer></script>
<script src="/assets/js/main.js" defer></script>
</body>
</html>
'''
    # česká typografie: nezlomitelná mezera po jednopísmenných předložkách/spojkách (jen v textu, ne v atributech)
    html = re.sub(r">([^<]+)<", lambda m: ">" + re.sub(r"(?<![\w])([kKsSvVzZoOuUaAiI]) ", "\\1\u00a0", m.group(1)) + "<", html)
    OUT[path] = html

def phead(crumbs, h1, lead, extra="", art=""):
    c = ' <span aria-hidden="true">/</span> '.join(f'<a href="{u}">{n}</a>' for u, n in crumbs[:-1]) + f' <span aria-hidden="true">/</span> <span>{crumbs[-1][1]}</span>'
    inner = f'''<nav class="crumbs" aria-label="Drobečková navigace">{c}</nav><h1 data-blur>{h1}</h1><p class="lead">{lead}</p>{extra}'''
    if art:
        return f'<section class="phead art"><div class="wrap"><div>{inner}</div>{art}</div>{WAVE}</section>'
    return f'<section class="phead"><div class="wrap">{inner}</div>{WAVE}</section>'

def faq_html(faq, title="Časté otázky"):
    items = "".join(f"<details><summary>{q}</summary><div><p>{a}</p></div></details>" for q, a in faq)
    return f'<section class="band"><div class="wrap"><div class="sec-head reveal"><h2>{title}</h2></div><div class="faq reveal">{items}</div></div></section>'

def cta(h="Pohovor tě nemusí zaskočit.", p="Napiš mi, kam míříš a kdy tě čeká pohovor. Ozvu se ti s návrhem termínu a s tím, co ti pomůže nejvíc.", href="/kontakt/", btn="Napsat Nele"):
    return f'''<section class="band" style="padding-top:0"><div class="wrap"><div class="cta reveal"><div><h2>{h}</h2><p>{p}</p></div>
<div class="btns"><a class="btn btn-light" href="{href}" data-magnet>{btn} {ARROW}</a></div></div></div></section>'''

# ---------------------------------------------------------------- scéna: převozník
def scene():
    wins = []
    for bx, by, bw, bh in [(962, 76, 66, 126), (1038, 104, 56, 98), (1104, 44, 62, 158)]:
        for yy in range(by + 12, by + bh - 14, 20):
            for xx in range(bx + 10, bx + bw - 12, 16):
                wins.append(f'<rect class="win" x="{xx}" y="{yy}" width="8" height="10" rx="1.5"/>')
    waves = "".join(f'<path d="M{x} {y} q15 -6 30 0 t30 0" fill="none" stroke="#fff" stroke-opacity=".35" stroke-width="2.5" stroke-linecap="round"/>' for y, off in [(262, 0), (290, 40), (318, 15)] for x in range(150 + off, 1200, 120))
    trees = "".join(f'<circle class="tree" cx="{x}" cy="{y}" r="{r}"/><rect x="{x-1.5}" y="{y+r-3}" width="3" height="10" style="fill:var(--ink)"/>' for x, y, r in [(32, 170, 16), (238, 178, 13), (60, 176, 11)])
    return f'''<div class="scene" aria-hidden="true">
<svg viewBox="0 0 1200 340" preserveAspectRatio="xMidYMax slice">
<circle cx="640" cy="92" r="54" style="fill:var(--accent);opacity:.14"/>
<path class="hill" d="M0 210 C200 120 380 170 520 150 C700 120 820 150 1000 110 C1100 90 1160 120 1200 130 V260 H0Z"/>
<rect class="water" x="0" y="232" width="1200" height="108"/>
<g class="waves">{waves}</g>
<rect class="bld" x="88" y="118" width="124" height="80"/><polygon class="roof" points="78,122 150,82 222,122"/>
<rect class="bld" x="140" y="160" width="20" height="38"/><rect x="104" y="136" width="20" height="16" rx="2" style="fill:var(--foam);stroke:var(--ink);stroke-width:2"/><rect x="176" y="136" width="20" height="16" rx="2" style="fill:var(--foam);stroke:var(--ink);stroke-width:2"/>
{trees}
<rect class="bld" x="962" y="76" width="66" height="126"/><rect class="bld" x="1038" y="104" width="56" height="98"/><rect class="bld" x="1104" y="44" width="62" height="158"/>
{''.join(wins)}
<path class="shore-l" d="M0 196 C80 184 180 182 258 204 C288 214 302 228 314 246 L314 340 L0 340Z"/>
<path class="shore-edge" d="M258 204 C288 214 302 228 314 246 L314 340 L300 340 C296 290 290 250 250 214Z" opacity=".5"/>
<path class="shore-l" d="M1200 196 C1110 184 990 186 922 206 C898 214 888 230 880 248 L880 340 L1200 340Z"/>
<path class="shore-edge" d="M922 206 C898 214 888 230 880 248 L880 340 L894 340 C898 290 904 250 932 214Z" opacity=".5"/>
<rect class="post" x="292" y="148" width="8" height="92" rx="2"/><rect class="post" x="892" y="148" width="8" height="92" rx="2"/>
<path class="cable" d="M296 152 Q596 176 896 152"/>
<g id="boat"><g id="boat-bob">
<line x1="356" y1="236" x2="356" y2="162" style="stroke:var(--ink);stroke-width:2.5"/><circle cx="356" cy="161" r="6" style="fill:var(--card);stroke:var(--ink);stroke-width:2.5"/>
<circle cx="333" cy="206" r="9" fill="#f2c7a5"/><path d="M324 204 q9 -14 18 0" style="fill:var(--ink)"/><rect x="323" y="215" width="20" height="24" rx="8" style="fill:var(--sand);stroke:var(--ink);stroke-width:2"/><rect x="317" y="218" width="8" height="15" rx="3" style="fill:var(--river)"/>
<circle cx="380" cy="202" r="9.5" fill="#e9b892"/><path d="M370 201 q10 -18 21 0 q2 10 -2 16 l-3 -12z" style="fill:#5a2e1e"/><rect x="369" y="212" width="22" height="27" rx="8" style="fill:var(--accent);stroke:var(--ink);stroke-width:2"/>
<path class="hull" d="M306 236 H414 L398 262 H322 Z"/><path d="M314 246 H406" style="stroke:var(--accent);stroke-width:3"/>
</g></g>
</svg>
<div class="scene-labels"><span>Kde jsi teď</span><span>Kde chceš být</span></div>
</div>'''

# ================================================================ ÚVOD
HOME_FAQ = [
 ("Nestačí mi na přípravu ChatGPT?", "Na šablonu životopisu nebo seznam častých otázek klidně ano. Jenže chatbot tě neuvidí ani neuslyší. Neřekne ti, že mluvíš moc rychle, že se vyhýbáš pohledu do kamery nebo že tvoje odpověď na otázku „Proč zrovna my?“ zní naučeně. Pohovor nanečisto s člověkem, který sám léta nabíral lidi, tě na skutečný rozhovor připraví mnohem líp."),
 ("Probíhá všechno online?", "Ano. Konzultace probíhají přes Teams, Google Meet, Skype nebo WhatsApp, takže je jedno, jestli bydlíš v Praze, v Ostravě nebo v zahraničí. Semináře pro střední školy můžou být i osobně."),
 ("Pro koho jsou vaše služby?", "Pro studenty a absolventy středních i vysokých škol, kteří hledají první práci, ale stejně tak pro každého, kdo hledá další práci nebo mění obor. Mými klienty jsou lidé zhruba od 20 do 60 let i víc."),
 ("Mám pohovor na konkrétní pozici. Připravíš mě přímo na ni?", "Ano, a tak je to nejlepší. Přípravu i pohovor nanečisto přizpůsobím konkrétní firmě a pozici, aby tě na skutečném pohovoru nic nezaskočilo."),
 ("Kolik to stojí?", "Mentoring stojí 2 000 Kč za hodinu, příprava na pohovor od A do Z 3 000 Kč a pohovor nanečisto 3 000 Kč. Obojí dohromady v balíčku vyjde na 5 500 Kč. Nejsem plátce DPH, ceny jsou konečné. Vše najdeš v <a href=\"/cenik/\">ceníku</a>."),
 ("Můžeme přijít ve více lidech?", "Ano. Tvorbu životopisu, motivační dopis a přípravu na pohovor (i balíčky 1B–4B) můžete absolvovat až ve třech a každý z vás dostane slevu 30 %."),
]

page("/", "Příprava na pohovor a mentoring: první i nová práce | První práce",
 "Příprava na pohovor, pohovor nanečisto a kariérní mentoring pro první práci i změnu práce. S někým, kdo přes 10 let sám vybíral lidi do týmů. Online po celé ČR.",
 f'''<section class="hero"><div class="wrap">
<span class="tag">První práce i změna práce · online po celé ČR</span>
<h1 data-blur>Příprava na pohovor, kterou za tebe AI neudělá</h1>
<p class="lead">Ať hledáš první práci, nebo po letech měníš tu dosavadní: životopis ti dnes vygeneruje každý chatbot. Jenže u pohovoru pak sedíš ty, ne on. Se mnou si projdeš otázky, které tě čekají, vyzkoušíš si pohovor nanečisto a dostaneš upřímnou zpětnou vazbu od někoho, kdo přes deset let sám vybíral lidi do týmů.</p>
<div class="btns"><a class="btn btn-primary" href="/kontakt/#objednat-pohovor" data-magnet>Chci se připravit na pohovor {ARROW}</a><a class="btn btn-ghost" href="#hra">Zahraj si pohovor</a></div>
<div class="mentor"><img src="/assets/img/nela-480.webp" width="52" height="52" alt="Nela Mizera"><span><b>Nela Mizera</b><span>Tvoje mentorka. Žádný robot.</span></span></div>
</div>{scene()}</section>
<section class="stats" aria-label="V číslech"><div class="wrap">
<div class="stat"><b><span data-count="14">14</span> let</b><span>praxe v obchodu, vedení týmů, IT i právu</span></div>
<div class="stat"><b><span data-count="10">10</span>+ let</b><span>vlastního náboru lidí do týmů</span></div>
<div class="stat"><b><span data-count="70">70</span> %</b><span>uchazečů, které jsem vybírala, byli čerství absolventi</span></div>
<div class="stat"><b>1 : 1</b><span>vždy individuálně, na míru tvé pozici</span></div>
</div></section>

<section class="band"><div class="wrap">
<div class="sec-head reveal"><h2>Nejen první práce. I ta další.</h2><p class="lead">Pohovor je stresující v pětadvaceti i v padesáti. Rozdíl je jen v otázkách, které padnou.</p></div>
<div class="who2">
<div class="card reveal"><span class="tag" style="align-self:flex-start">Začínáš</span><h3>Hledáš první práci</h3><p class="muted">Končíš školu, nemáš praxi a nevíš, co od pohovoru čekat. Ukážu ti, jak mluvit o tom, co už umíš, i když to zatím není „práce“.</p><a class="link" href="/priprava-na-pohovor/">Příprava na pohovor {ARROW}</a></div>
<div class="card reveal"><span class="tag" style="align-self:flex-start">Měníš</span><h3>Chceš změnit práci nebo obor</h3><p class="muted">Po letech v jedné firmě nebo oboru chceš jinam. Pomůžu ti pojmenovat, co přinášíš, vysvětlit změnu u pohovoru a nepodstřelit se u mzdy.</p><a class="link" href="/zmena-prace/">Změna práce {ARROW}</a></div>
</div></div></section>

<section class="band foam"><div class="wrap">
<div class="sec-head reveal"><h2>AI ti pomůže s textem. S pohovorem ti pomůže člověk.</h2>
<p class="lead">Umělou inteligenci klidně používej, na šablony a první nápady je skvělá. Pohovor ale není test z vědomostí. Je to rozhovor dvou lidí a rozhoduje v něm, jak působíš, jak reaguješ na nečekané a jestli ti věří.</p></div>
<div class="vs">
<div class="card reveal"><h3>Co zvládne chatbot</h3><ul class="ticks crosses">
<li>Vygeneruje šablonu životopisu</li><li>Vypíše seznam typických otázek</li><li>Opraví překlepy a učeše formulace</li><li>Napíše obecný motivační dopis, jaký mají všichni</li></ul></div>
<div class="card human reveal"><h3>Co s tebou udělám já</h3><ul class="ticks">
<li>Uslyším, kde se ti třese hlas, kde se zbytečně omlouváš a kde přesvědčuješ</li>
<li>Položím doplňující otázku, kterou nečekáš. Přesně jako skutečný personalista</li>
<li>Řeknu ti narovinu, proč tvoje odpověď nezabrala a jak ji postavit líp</li>
<li>Připravím tě na konkrétní firmu a pozici, ne na „průměrný pohovor“</li>
<li>Zkontroluju první dojem: oblečení, kameru, světlo i řeč těla</li>
<li>Zůstanu ti k dispozici: po přípravě máš ještě 30 minut konzultace do 3 měsíců</li></ul></div>
</div></div></section>
{game()}
<section class="band"><div class="wrap">
<div class="sec-head reveal"><h2>S čím ti pomůžu</h2><p class="lead">Jádrem mojí práce je to, co se nedá vygenerovat: příprava na pohovor, trénink nanečisto a osobní mentoring.</p></div>
<div class="feat">
<article class="card main reveal"><span class="tag">Nejvíc pomůže</span><h3>Příprava na pohovor od A do Z</h3>
<p class="muted">Projdeš celý průběh pohovoru, otázky, které tě čekají, i ty záludné. Naučíš se mluvit o sobě, o slabinách i o mzdě. Když už víš, kam jdeš, připravíš se přímo na tu firmu.</p>
<div class="foot"><span class="price">3 000 Kč <small>· 1,5 h + 30 min do 3 měs.</small></span><a class="link" href="/priprava-na-pohovor/">Detail {ARROW}</a></div></article>
<article class="card reveal"><span class="tag">Trénink</span><h3>Pohovor nanečisto</h3>
<p class="muted">Zažiješ si pohovor tak, jak doopravdy proběhne, a hned potom dostaneš podrobnou zpětnou vazbu: co fungovalo, co ne a co říct jinak.</p>
<div class="foot"><span class="price">3 000 Kč <small>· 45–60 + 30 min</small></span><a class="link" href="/priprava-na-pohovor/#pohovor-nanecisto">Detail {ARROW}</a></div></article>
<article class="card reveal"><span class="tag">Osobně</span><h3>Kariérní mentoring</h3>
<p class="muted">Hodina jen o tobě: co vlastně chceš dělat, kde hledat, jak se odlišit, jak růst v práci nebo jak zvládnout změnu oboru.</p>
<div class="foot"><span class="price">2 000 Kč <small>· 1 h online</small></span><a class="link" href="/mentoring/">Detail {ARROW}</a></div></article>
</div>
<div class="mini">
<a class="card reveal" href="/priprava-na-pohovor/#pohovor-na-vysokou-skolu" style="text-decoration:none"><h3>Pohovor na vysokou školu</h3><p class="muted small">Příprava na ústní přijímačky na míru konkrétní škole.</p><span class="price">2 500 Kč</span></a>
<a class="card reveal" href="/nase-sluzby/#zivotopis" style="text-decoration:none"><h3>Životopis a motivační dopis</h3><p class="muted small">Ne šablona, ale dokumenty, které o tobě něco řeknou.</p><span class="price">od 1 000 Kč</span></a>
<a class="card reveal" href="/nase-sluzby/#seminar" style="text-decoration:none"><h3>Seminář pro střední školy</h3><p class="muted small">„Být ready na novou životní etapu“ pro 3. a 4. ročníky.</p><span class="price">dohodou</span></a>
<a class="card reveal" href="/e-learning/" style="text-decoration:none"><h3>E-learning</h3><p class="muted small">Studentův průvodce galaxií První práce.</p><span class="price">250 Kč</span></a>
</div>
<p class="reveal" style="margin-top:28px"><b>Doporučený balíček:</b> příprava na pohovor + pohovor nanečisto za <span class="nowrap">5 500 Kč</span> místo <span class="nowrap">6 000 Kč</span>. <a class="link" href="/cenik/">Celý ceník {ARROW}</a></p>
</div></section>

<section class="band foam"><div class="wrap">
<div class="sec-head reveal"><h2>Jak to probíhá</h2></div>
<ol class="steps">
<li class="reveal"><h3>Napíšeš mi</h3><p class="muted">Přes formulář nebo e-mail. Stačí pár vět o tom, kam míříš a kdy tě pohovor čeká.</p></li>
<li class="reveal"><h3>Domluvíte si termín</h3><p class="muted">Ozvu se ti s návrhem času, který ti vyhovuje.</p></li>
<li class="reveal"><h3>Setkání online</h3><p class="muted">Přes Teams, Meet, Skype nebo WhatsApp. Odkudkoli, klidně z kolejí.</p></li>
<li class="reveal"><h3>Jdeš na to připravený</h3><p class="muted">A když se po přípravě na pohovor objeví nová otázka, máš ještě 30 minut konzultace do 3 měsíců.</p></li>
</ol></div></section>

<section class="band"><div class="wrap about">
<div class="portrait reveal"><picture><source srcset="/assets/img/nela-480.webp 480w, /assets/img/nela-800.webp 800w" sizes="(max-width:860px) 90vw, 40vw" type="image/webp"><img src="/assets/img/nela-800.jpg" srcset="/assets/img/nela-480.jpg 480w, /assets/img/nela-800.jpg 800w" sizes="(max-width:860px) 90vw, 40vw" width="800" height="1421" alt="Nela Mizera, kariérní mentorka a zakladatelka První práce" loading="lazy"></picture><div><b>Nela Mizera, MBA</b><span>mentorka a zakladatelka První práce</span></div></div>
<div class="reveal"><h2>Seděla jsem na druhé straně stolu</h2>
<p>Za čtrnáct let praxe jsem prošla obchodem, vedením týmů v call centru, back office, reklamacemi i krizovým a procesním řízením v IT. Dnes řídím advokátní kancelář. Víc než deset let jsem sama vybírala lidi do svých týmů.</p>
<p>Zhruba sedm z deseti uchazečů byli čerství absolventi. A spousta z nich odešla s nepořízenou, i když z nich mohli být skvělí kolegové. Kvůli slabému životopisu, nejisté komunikaci, nevhodnému oblečení nebo prostě proto, že nevěděli, co je na pohovoru čeká. Ve škole tohle nikdo neučí. Proto vznikla První práce.</p>
<p><a class="link" href="/o-nas/">Celý příběh {ARROW}</a></p></div>
</div></section>

<section class="band foam"><div class="wrap">
<div class="sec-head reveal"><h2>Kam se klienti dostali</h2></div>
<div class="cards">
<figure class="card reveal" style="margin:0"><blockquote class="quote">„Díky Nele jsem si udělala nejen super CVčko…“</blockquote><p class="muted">Po přípravě životopisu a pohovoru získala svou první práci.</p><figcaption class="who"><span class="av">LP</span><span><b>Lenka Pavlíčková</b><span>Consumer engagement assistant, British American Tobacco</span></span></figcaption></figure>
<figure class="card reveal" style="margin:0"><p class="quote">Po úpravě životopisu a nácviku pohovoru získal práci, o kterou opravdu stál.</p><figcaption class="who"><span class="av">MZ</span><span><b>Michael Zlatuška</b><span>Recruiter, Notino</span></span></figcaption></figure>
</div></div></section>
{faq_html(HOME_FAQ)}
{cta()}''',
 ld=[faq_ld(HOME_FAQ)], current="/")

# ================================================================ MENTORING
M_FAQ = [
 ("Jak se na mentoring připravit?", "Stačí si rozmyslet, co tě teď nejvíc trápí nebo kam se chceš posunout. Pokud máš životopis nebo inzerát, který tě láká, vezmi ho s sebou. Zbytek se vyřeší na místě."),
 ("Stačí jedna konzultace?", "Často ano: odejdeš s jasným plánem dalších kroků. Pokud budeš chtít pokračovat, dá se domluvit další setkání."),
 ("Je mentoring jen pro absolventy?", "Ne. Pomáhám i lidem, kteří po letech mění práci nebo obor, vracejí se do práce nebo chtějí růst tam, kde jsou. Moji klienti jsou zhruba od 20 do 60+ let."),
 ("Jak se liší mentoring od koučinku?", "Kouč se hlavně ptá a nechává tě najít odpovědi. Já se taky ptám, ale navíc ti otevřeně řeknu, co vidím, a předám ti zkušenost z druhé strany stolu: jak uvažuje ten, kdo vybírá."),
]
page("/mentoring/", "Kariérní mentoring online: první i další práce | První práce",
 "Osobní kariérní mentoring online s mentorkou, která 10 let sama nabírala lidi. Hledání práce, změna oboru, kariérní růst. 1 hodina za 2 000 Kč.",
 phead([("/", "Úvod"), ("/mentoring/", "Kariérní mentoring")], "Kariérní mentoring: hodina jen o tobě a tvé práci",
  "Ne obecné rady z internetu, ale rozhovor s někým, kdo ví, jak uvažuje ten, kdo vybírá. Pro první práci, další krok i změnu oboru.",
  f'<div class="btns"><a class="btn btn-primary" href="/kontakt/#objednat-mentoring" data-magnet>Objednat mentoring {ARROW}</a><span class="price" style="align-self:center">2 000 Kč <small>· 1 h online</small></span></div>', ILL_MENTOR) +
 f'''<section class="band"><div class="wrap split">
<div class="reveal"><h2>O čem se dá mluvit</h2>
<p>Mentoring je otevřený rozhovor o čemkoli, co souvisí s hledáním práce, pohovory, kariérou a tvým potenciálem. Cílem je, abys odcházel s jasnou hlavou a konkrétními kroky.</p>
<ul class="ticks"><li>Co vlastně chceš dělat a v čem jsi dobrý</li><li>Kde hledat práci a jak číst inzeráty mezi řádky</li><li>Jak se odlišit od desítek dalších uchazečů</li><li>Jak se prezentovat online a na LinkedInu</li><li>Jak zvládnout změnu oboru nebo první práci po škole</li><li>Jak růst v současné práci a mluvit o povýšení</li></ul></div>
<div class="card reveal" style="background:var(--river);color:var(--on-river);border:0"><h3>Proč ne chatbot?</h3>
<p>AI ti napíše deset obecných tipů za vteřinu. Neví ale, jak působíš, co tě brzdí ani jak se na tebe bude dívat člověk, který rozhoduje.</p>
<p>Na mentoringu dostaneš zpětnou vazbu na sebe, ne na průměrného uchazeče. A zkušenost někoho, kdo vedl týmy a sám vybíral, koho přijme.</p>
<p style="margin:0"><a class="btn btn-light" href="/kontakt/#objednat-mentoring">Domluvit termín {ARROW}</a></p></div>
</div></section>
<section class="band foam"><div class="wrap">
<div class="sec-head reveal"><h2>Pro koho je mentoring</h2></div>
<div class="cards">
<div class="card reveal"><h3>Absolventi a studenti</h3><p class="muted">Končíš školu a nevíš, kde začít? Najdeš směr, sestavíš si plán a připravíš se na první pohovory.</p></div>
<div class="card reveal"><h3>Ti, kdo mění práci</h3><p class="muted">Po letech v jednom oboru chceš jinam. Pomůžu ti pojmenovat, co umíš, a prodat to v novém prostředí.</p></div>
<div class="card reveal"><h3>Ti, kdo chtějí růst</h3><p class="muted">Jsi v práci spokojený, ale chceš dál. Probereš, jak se zviditelnit a jak o svém posunu mluvit.</p></div>
</div></div></section>
{faq_html(M_FAQ)}
{cta("Udělej si hodinu jasno.", "Hodina mentoringu online za 2 000 Kč. Napiš mi, co řešíš, a ozvu se s termínem.", "/kontakt/#objednat-mentoring", "Objednat mentoring")}''',
 ld=[service_ld("Kariérní mentoring", "Individuální kariérní mentoring online: hledání práce, pohovory, kariérní růst a změna oboru.", "/mentoring/", "2000"),
     crumbs_ld([("/", "Úvod"), ("/mentoring/", "Kariérní mentoring")]), faq_ld(M_FAQ)], current="/mentoring/", ogtype="article")

# ================================================================ PŘÍPRAVA NA POHOVOR
QUESTIONS = [
 ("Řekněte nám něco o sobě.", "Nejde o životopis vyprávěný nahlas. Stačí krátký příběh: kdo jsi, co umíš a proč sedíš právě tady."),
 ("Proč chcete pracovat právě u nás?", "Tady se pozná, jestli jsi o firmě něco zjistil. Obecná odpověď je nejrychlejší cesta ven."),
 ("Jaká je vaše největší slabina?", "Odpověď „jsem perfekcionista“ už nikoho nepřesvědčí. Na přípravě se naučíš mluvit o slabině upřímně a s nadhledem."),
 ("Kde se vidíte za pět let?", "Nikdo nečeká přesný plán. Čeká, jestli dává smysl, že u nich chceš zůstat a růst."),
 ("Jaké máte platové představy?", "Otázka, která vyděsí většinu absolventů. Připravíš si konkrétní číslo a argumenty, jak ho obhájit."),
 ("Máte na nás nějaké otázky?", "Odpověď „ne, děkuju“ je promarněná šance. Připravíš si otázky, které ukážou, že přemýšlíš."),
]
P_FAQ = [
 ("Kdy se na pohovor začít připravovat?", "Ideálně hned, jak dostaneš pozvánku. Čím víc času, tím víc toho stihneš natrénovat. Pokud tě pohovor čeká brzy, napiš mi a uvidíme, jaký nejbližší termín se dá stihnout."),
 ("Připravíš mě i na online pohovor?", "Ano. Online pohovor má svá pravidla: kamera, světlo, zvuk, pozadí, pohled do objektivu. Všechno si vyzkoušíš přímo v hovoru."),
 ("Jaký je rozdíl mezi přípravou a pohovorem nanečisto?", "Při přípravě procházíš otázky a stavíš odpovědi. Pohovor nanečisto je ostrá simulace: já jsem personalista, ty uchazeč, a zpětnou vazbu dostaneš až na konci. Nejvíc pomůže obojí, proto je v balíčku za 5 500 Kč."),
 ("Co je ta konzultace do 3 měsíců?", "K přípravě na pohovor od A do Z máš 30 minut konzultace, kterou můžeš využít kdykoli během tří měsíců. Třeba před dalším kolem pohovoru nebo když dostaneš nabídku."),
 ("Pomůžeš i s přijímacím pohovorem na vysokou školu?", "Ano, je to samostatná služba za 2 500 Kč. Příprava trvá 1,5 hodiny online a přizpůsobím ji konkrétní škole a oboru."),
]
qs = "".join(f'<div class="card reveal"><h3>„{q}“</h3><p class="muted">{a}</p></div>' for q, a in QUESTIONS)
page("/priprava-na-pohovor/", "Příprava na pohovor a pohovor nanečisto online | První práce",
 "Příprava na pracovní pohovor od A do Z a pohovor nanečisto s detailní zpětnou vazbou. Online, na míru konkrétní pozici. Od 3 000 Kč, balíček 5 500 Kč.",
 phead([("/", "Úvod"), ("/priprava-na-pohovor/", "Příprava na pohovor")], "Příprava na pohovor a pohovor nanečisto",
  "Na pohovoru rozhoduje pár minut a první dojem. Natrénuj je s někým, kdo přes deset let sám vedl pohovory a vybíral lidi do týmů.",
  f'<div class="btns"><a class="btn btn-primary" href="/kontakt/#objednat-balicek" data-magnet>Chci přípravu i pohovor nanečisto {ARROW}</a><a class="btn btn-ghost" href="#priprava">Co obsahuje příprava</a></div>', ILL_INTERVIEW) +
 f'''<section class="band"><div class="wrap">
<div class="svc" id="priprava"><div class="reveal"><h2>Příprava na pohovor od A do Z</h2>
<p>Provedu tě celým průběhem pohovoru, od pozdravu po otázky, které položíš ty. Nejvíc času patří samotnému rozhovoru: co se tě zeptají, jak odpovědět a jak u toho působit.</p>
<ul class="ticks"><li>Nejčastější i záludné otázky a jak na ně stavět odpovědi</li><li>Jak mluvit o sobě, svých zkušenostech i slabinách</li><li>Jak odpovědět na otázku na mzdu</li><li>První dojem: oblečení, řeč těla, online pohovor přes kameru</li><li>Otázky, které položíš ty a které tě odliší</li><li>Když už víš, kam jdeš: příprava přímo na danou firmu a pozici</li></ul></div>
<aside class="box reveal"><div class="price">3 000 Kč</div><p class="muted small">1 h 30 min online příprava + 30 min konzultace kdykoli do 3 měsíců</p><a class="btn btn-primary" href="/kontakt/#objednat-pohovor" style="width:100%">Objednat přípravu</a></aside></div>

<div class="svc" id="pohovor-nanecisto"><div class="reveal"><h2>Pohovor nanečisto</h2>
<p>Ostrá generálka. Já hraju personalistu, ty uchazeče, a pohovor proběhne tak, jak by proběhl doopravdy, včetně doplňujících otázek a chvil ticha. Hned potom dostaneš podrobnou zpětnou vazbu.</p>
<ul class="ticks"><li>Simulace skutečného pohovoru online (45–60 min)</li><li>Detailní zpětná vazba (30 min): obsah, projev, řeč těla</li><li>Konkrétní věty, které říct jinak</li><li>Na míru pozici, na kterou se hlásíš</li></ul>
<p class="muted">Tohle žádná AI neudělá: nesedí naproti tobě a nevidí, jak reaguješ pod tlakem.</p></div>
<aside class="box reveal"><div class="price">3 000 Kč</div><p class="muted small">45–60 min pohovor + 30 min zpětná vazba, online</p><a class="btn btn-primary" href="/kontakt/#objednat-nanecisto" style="width:100%">Objednat pohovor nanečisto</a></aside></div>

<div class="svc reveal" id="balicek" style="background:var(--river);color:var(--on-river);border-radius:24px;padding:clamp(24px,4vw,44px);border:0">
<div><h2>Příprava + pohovor nanečisto</h2><p style="opacity:.88">Nejdřív příprava, pak ostrá zkouška. Kombinace, která dává největší jistotu.</p></div>
<div><div class="price" style="font-size:32px">5 500 Kč <small style="color:rgba(243,251,252,.75)">místo 6 000 Kč</small></div><p style="opacity:.85" class="small">Včetně 30 min konzultace do 3 měsíců</p><a class="btn btn-light" href="/kontakt/#objednat-balicek">Objednat balíček {ARROW}</a></div></div>

<div class="svc" id="pohovor-na-vysokou-skolu"><div class="reveal"><h2>Ústní pohovor na vysokou školu</h2>
<p>Přijímací pohovor na vysokou školu má svá specifika. Připravím tě na něj od začátku do konce a když už víš, na kterou školu a obor jdeš, přizpůsobím přípravu přímo jim.</p>
<ul class="ticks"><li>Jak představit sebe a svou motivaci ke studiu</li><li>Typické otázky komisí a jak na ně odpovídat</li><li>Projev, nervozita, první dojem</li></ul></div>
<aside class="box reveal"><div class="price">2 500 Kč</div><p class="muted small">1 h 30 min online příprava</p><a class="btn btn-primary" href="/kontakt/#objednat-vs" style="width:100%">Objednat přípravu</a></aside></div>
</div></section>

<section class="band foam"><div class="wrap">
<div class="sec-head reveal"><h2>Otázky, na kterých to nejčastěji skřípe</h2><p class="lead">Zní jednoduše. Právě proto na nich spousta uchazečů pohoří. Na přípravě je rozebereš do hloubky.</p></div>
<div class="qa">{qs}</div></div></section>
{game("Vyzkoušej si pohovor naostro", "Čtyři typy pohovoru, záludné odpovědi a doplňující otázky. Na skutečném pohovoru nanečisto je to ještě těžší: odpovědi nevybíráš, musíš je vymyslet.")}
{faq_html(P_FAQ)}
{cta("Jdi na pohovor s jistotou, ne s nadějí.", "Napiš mi, na jakou pozici a kdy tě pohovor čeká. Ozvu se s termínem přípravy.", "/kontakt/#objednat-pohovor", "Domluvit přípravu")}''',
 ld=[service_ld("Příprava na pohovor od A do Z", "Individuální příprava na pracovní pohovor online, na míru konkrétní pozici.", "/priprava-na-pohovor/", "3000"),
     service_ld("Pohovor nanečisto", "Simulace pracovního pohovoru online s detailní zpětnou vazbou.", "/priprava-na-pohovor/#pohovor-nanecisto", "3000"),
     service_ld("Příprava na ústní pohovor na vysokou školu", "Příprava na přijímací pohovor na VŠ online.", "/priprava-na-pohovor/#pohovor-na-vysokou-skolu", "2500"),
     crumbs_ld([("/", "Úvod"), ("/priprava-na-pohovor/", "Příprava na pohovor")]), faq_ld(P_FAQ)], current="/priprava-na-pohovor/", ogtype="article")


# ================================================================ ZMĚNA PRÁCE
Z_FAQ = [
 ("Není na změnu práce nebo oboru pozdě?", "Moji klienti mají od 20 do 60 a víc let. Věk na pohovoru roli hraje, ale méně, než si lidé myslí. Mnohem víc rozhoduje, jestli umíš vysvětlit, proč měníš a co nového přinášíš. Na tom se dá zapracovat."),
 ("Jak u pohovoru vysvětlit, proč odcházím?", "Mluv o tom, kam jdeš, ne od čeho utíkáš. Pomlouvání bývalého šéfa nebo firmy je nejčastější chyba zkušených uchazečů. Na přípravě si odpověď postavíš tak, aby byla upřímná a přitom tě neshazovala."),
 ("Mám nejdřív dát výpověď, nebo hledat novou práci?", "To je tvoje rozhodnutí a záleží na tvé situaci. Pro pohovor obecně platí, že kdo ještě pracuje, vyjednává z pevnější pozice. Na mentoringu se dá probrat, co je pro tebe nejbezpečnější cesta."),
 ("Budu muset začínat s nižší mzdou?", "Při změně oboru někdy ano, při změně firmy ve stejném oboru spíš ne. Připravíš si konkrétní číslo opřené o to, co umíš, a argumenty, jak ho obhájit."),
 ("Jak přepsat životopis po letech v jednom oboru?", "Nepíšeš historii, ale nabídku pro novou pozici. Vyberou se zkušenosti, které se dají přenést, a popíšou se jazykem nového oboru. To je služba Tvorba životopisu za 1 500 Kč."),
]
page("/zmena-prace/", "Změna práce a oboru: příprava na pohovor | První práce",
 "Chceš změnit práci nebo obor? Pomůžu ti vysvětlit změnu u pohovoru, přepsat životopis a nepodstřelit se u mzdy. Mentoring a pohovor nanečisto online.",
 phead([("/", "Úvod"), ("/zmena-prace/", "Změna práce")], "Změna práce bez skoku do neznáma",
  "Po letech v jedné firmě nebo oboru je pohovor jiný než po škole. Ptají se, proč odcházíš, jestli se nebojíš začít znovu a kolik chceš. Na tohle se dá připravit.",
  f'<div class="btns"><a class="btn btn-primary" href="/kontakt/#objednat-mentoring" data-magnet>Probrat změnu na mentoringu {ARROW}</a><a class="btn btn-ghost" href="#hra">Zkusit pohovor ve hře</a></div>', ILL_MENTOR.replace('id="cm"','id="cz"').replace('#cm)','#cz)')) +
 f'''<section class="band"><div class="wrap split">
<div class="reveal"><h2>Na čem lidé při změně práce nejčastěji ztroskotají</h2>
<ul class="ticks crosses"><li>Vysvětlují, od čeho utíkají, místo toho, kam jdou</li><li>Pomlouvají bývalého šéfa nebo firmu</li><li>Mají životopis psaný pro starou práci, ne pro tu novou</li><li>Podceňují zkušenosti, které se dají přenést do jiného oboru</li><li>Neví, jakou mzdu říct, a buď se podstřelí, nebo přestřelí</li><li>Zapomněli, jak pohovor funguje, protože ho dlouho nezažili</li></ul></div>
<div class="reveal"><h2>Jak ti pomůžu</h2>
<ul class="ticks"><li><b>Mentoring:</b> ujasníš si, co chceš, kam a s čím jdeš (2 000 Kč / 1 h)</li><li><b>Životopis pro nový směr:</b> tvé zkušenosti přeložené do jazyka nové pozice (1 500 Kč)</li><li><b>Příprava na pohovor:</b> otázky, které padají právě zkušeným uchazečům (3 000 Kč)</li><li><b>Pohovor nanečisto:</b> generálka s detailní zpětnou vazbou (3 000 Kč)</li></ul>
<p class="muted">Všechno online, na míru tvé situaci. <a href="/cenik/">Celý ceník</a></p></div>
</div></section>
<section class="band foam"><div class="wrap">
<div class="sec-head reveal"><h2>Otázky, které padají právě tobě</h2><p class="lead">Absolventa se ptají na motivaci. Zkušeného uchazeče na důvody, loajalitu a peníze.</p></div>
<div class="qa">
<div class="card reveal"><h3>„Proč odcházíte z dosavadní práce?“</h3><p class="muted">Nejzrádnější otázka. Upřímně, stručně a bez pomlouvání.</p></div>
<div class="card reveal"><h3>„Proč po tolika letech měníte obor?“</h3><p class="muted">Změna musí znít jako logický krok, ne jako útěk.</p></div>
<div class="card reveal"><h3>„Nebude vám vadit, že vás povede mladší kolega?“</h3><p class="muted">Otázka, kterou si personalista myslí, i když ji nevysloví.</p></div>
<div class="card reveal"><h3>„Nejste na tuhle pozici překvalifikovaný?“</h3><p class="muted">Musíš přesvědčit, že u nich zůstaneš a nebudeš se nudit.</p></div>
<div class="card reveal"><h3>„Kolik jste bral v minulé práci?“</h3><p class="muted">Nemusíš říct všechno. Naučíš se odpovědět tak, aby ses nepodstřelil.</p></div>
<div class="card reveal"><h3>„Kde se vidíte za pět let?“</h3><p class="muted">U zkušených lidí se tím ověřuje, jestli neodejdou za rok.</p></div>
</div></div></section>
{game("Vyzkoušej si pohovor při změně oboru", "Ve hře vyber pohovor „Změna oboru“. Čtyři odpovědi, všechny znějí rozumně, a jen jedna opravdu zabere.")}
{faq_html(Z_FAQ)}
{cta("Změna je velký krok. Nedělej ho naslepo.", "Napiš mi, odkud a kam chceš. Na mentoringu z toho vznikne plán a na přípravě ho natrénuješ.", "/kontakt/#objednat-mentoring", "Domluvit mentoring")}''',
 ld=[service_ld("Kariérní poradenství při změně práce", "Mentoring, životopis a příprava na pohovor pro lidi, kteří mění práci nebo obor.", "/zmena-prace/", "2000"),
     crumbs_ld([("/", "Úvod"), ("/zmena-prace/", "Změna práce")]), faq_ld(Z_FAQ)], current="/zmena-prace/", ogtype="article")


# ================================================================ APLIKACE
I_SVG = {
 "q": '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/><path d="M9.5 9.5a2.5 2.5 0 1 1 3.5 2.3c-.6.3-1 .9-1 1.6v.4M12 17h.01"/></svg>',
 "mic": '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/></svg>',
 "eye": '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/></svg>',
 "cv": '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M14 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z"/><path d="M14 3v6h6M8 13h8M8 17h5"/></svg>',
 "chart": '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/></svg>',
 "list": '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M9 6h11M9 12h11M9 18h11"/><path d="m4 6 1 1 2-2M4 12l1 1 2-2M4 18l1 1 2-2"/></svg>',
}
APP_FAQ = [
 ("Co je PWA aplikace?", "PWA je aplikace, která běží v prohlížeči, ale chová se jako běžná aplikace: má ikonu na ploše, otevírá se přes celou obrazovku a aktualizuje se sama. Nestahuje se z App Storu ani Google Play. Otevřeš odkaz, klepneš na „Přidat na plochu“ a je hotovo."),
 ("Na čem aplikace poběží?", "Na mobilu a tabletu: iPhone, iPad i zařízení s Androidem. Je navržená pro dotykovou obrazovku, protože se s ní nejlíp trénuje tam, kde ji máš pořád po ruce."),
 ("Kolik bude stát?", "499 Kč jednorázově. Žádné předplatné, které by se samo obnovovalo. Přesné podmínky přístupu budou zveřejněné při spuštění."),
 ("Kdy bude k dispozici?", "Aplikace je ve vývoji. Když zanecháš e-mail, dám ti vědět jako první, jakmile ji spustím."),
 ("Nahradí aplikace osobní přípravu?", "Ne a nemá to ani za cíl. V aplikaci se naučíš pravidla a vyzkoušíš si situace. Naostro, vlastními slovy a se zpětnou vazbou na projev to nejlíp natrénuješ na <a href=\"/priprava-na-pohovor/#pohovor-nanecisto\">pohovoru nanečisto</a>."),
 ("Co se děje s mými nahrávkami?", "Nahrávky tvých odpovědí zůstávají jen v tvém zařízení. Nikam se neodesílají."),
]
SCR_PICK = """<div class="scr"><div class="bar"><img src="/assets/img/mark.png" alt="">Trenažér pohovorů</div><div class="pad">
<span class="ttl">Na jaký pohovor se chystáš?</span><span class="sub">Vyber situaci a obor</span>
<div class="opt on"><b>První práce</b><br><span class="sub">po střední nebo vysoké škole</span></div>
<div class="opt"><b>Brigáda</b><br><span class="sub">při škole, o prázdninách</span></div>
<div class="opt"><b>Změna práce</b><br><span class="sub">nový obor, nová firma</span></div>
<div class="opt"><b>Přijímačky na VŠ</b><br><span class="sub">ústní pohovor</span></div>
<span class="chip">Obor: marketing</span><div class="btn2">Začít simulaci</div></div></div>"""
SCR_Q = """<div class="scr"><div class="bar"><img src="/assets/img/mark.png" alt="">Otázka 3 z 8</div><div class="pad">
<div class="tbar"><i style="width:62%"></i></div><span class="sub">zbývá 19 s</span><div class="face"></div>
<span class="ttl" style="text-align:center">„Proč odcházíte z dosavadní práce?“</span>
<div class="opt">Šéf byl nemožný a firma se špatně řídila.</div>
<div class="opt on">Chci se posunout k práci s daty a tady k tomu vidím prostor.</div>
<div class="opt">Byla to vzájemná dohoda.</div>
<span class="sub" style="text-align:center">Personalista přikývne a něco si zapíše.</span></div></div>"""
SCR_RES = """<div class="scr"><div class="bar"><img src="/assets/img/mark.png" alt="">Výsledek</div><div class="pad">
<span class="sub" style="text-align:center">Změna práce · marketing</span><div class="big">78 %</div>
<span class="ttl" style="text-align:center">Zveme vás do druhého kola</span>
<div class="row"><span>Konkrétnost</span><div class="tbar"><i style="width:84%"></i></div><b>84</b></div>
<div class="row"><span>Motivace</span><div class="tbar"><i style="width:70%"></i></div><b>70</b></div>
<div class="row"><span>Sebejistota</span><div class="tbar"><i style="width:58%"></i></div><b>58</b></div>
<div class="row"><span>Upřímnost</span><div class="tbar"><i style="width:91%"></i></div><b>91</b></div>
<div class="opt" style="background:#f2f5f7;border:0"><b>Zapracuj na:</b> sebejistotě. Neomlouvej se a nezlehčuj.</div>
<div class="btn2">Rozbor odpovědí</div></div></div>"""
SCR_CV = """<div class="scr"><div class="bar"><img src="/assets/img/mark.png" alt="">Životopis podle oboru</div>
<div class="pad" style="padding-bottom:0;flex:none"><span class="ttl">Vyber vzhled podle oboru, kam se hlásíš</span><span class="sub">Obsah zůstane, změní se styl</span></div>
<div class="cvs">
<div class="cv"><div class="h" style="background:#2f6462"></div><b>Kancelář a finance</b><i></i><i class="s"></i><i></i><i class="s"></i><i></i></div>
<div class="cv"><div class="h" style="background:linear-gradient(90deg,#d63f1f,#ffb347)"></div><b>Kreativa a marketing</b><i></i><i></i><i class="s"></i><i></i><i class="s"></i></div>
<div class="cv"><div class="h" style="background:#0b1414"></div><b>IT a technika</b><i class="s"></i><i></i><i></i><i class="s"></i><i></i></div>
<div class="cv"><div class="h" style="background:#5cb6b5"></div><b>Zdravotnictví a péče</b><i></i><i class="s"></i><i></i><i></i><i class="s"></i></div>
</div></div>"""
APP_FEATS = [
 ("q", "Simulace pohovoru na míru", "Vybereš situaci (první práce, brigáda, změna práce, vysoká škola) i obor. Otázky, časový limit a doplňující dotazy jako na skutečném pohovoru."),
 ("list", "Stovky otázek s rozborem", "Ke každé odpovědi vysvětlení, proč zabrala nebo nezabrala, a jak by zněla lepší. Všechny odpovědi znějí rozumně, takže se nedá tipovat."),
 ("mic", "Trénink nahlas", "Aplikace položí otázku, ty odpovíš nahlas a nahraješ se. Pak si poslechneš sebe vedle vzorové odpovědi a kontrolního seznamu."),
 ("eye", "První dojem", "Co si obléct podle oboru, jak nastavit kameru, světlo a zvuk na online pohovoru a na co si dát pozor v řeči těla."),
 ("cv", "Životopis podle oboru", "Životopis se vzhledem, který sedí oboru, kam se hlásíš. Jinak vypadá do kanceláře, jinak do kreativy nebo IT."),
 ("chart", "Pokrok a slabá místa", "Aplikace si pamatuje, kde chybuješ, a dává ti tyhle situace znovu. Vidíš, jak se zlepšuješ v konkrétnosti, motivaci i sebejistotě."),
]
_fl = "".join(f'<article class="card reveal"><div class="ico">{I_SVG[i]}</div><h3>{t}</h3><p class="muted">{d}</p></article>' for i, t, d in APP_FEATS)
_app_body = phead([("/", "Úvod"), ("/aplikace/", "Aplikace")], "Trenažér pohovorů do mobilu a tabletu",
  "Připravuj se na pohovor kdykoli a kdekoli: v tramvaji, večer na gauči nebo hodinu před pohovorem. Se stejným přístupem jako na osobní přípravě, jen svým tempem.",
  f'<div class="btns" style="align-items:center"><a class="btn btn-primary" href="#upozornit" data-magnet>Chci vědět o spuštění {ARROW}</a><span class="soon">Ve vývoji</span></div>') + f"""<section class="band"><div class="wrap">
<div class="sec-head reveal"><h2>Jak bude vypadat</h2><p class="lead">Náhledy z vývoje aplikace. Finální podoba se ještě může lišit.</p></div>
<div class="gallery reveal">
<div class="devices" id="devs" tabindex="0" aria-label="Ukázky obrazovek aplikace">
<figure class="devwrap"><div class="dev">{SCR_PICK}</div><figcaption>Výběr situace a oboru</figcaption></figure>
<figure class="devwrap"><div class="dev">{SCR_Q}</div><figcaption>Simulace s časovým limitem</figcaption></figure>
<figure class="devwrap"><div class="dev">{SCR_RES}</div><figcaption>Výsledek a rozbor</figcaption></figure>
<figure class="devwrap"><div class="dev tab">{SCR_CV}</div><figcaption>Tablet: životopis podle oboru</figcaption></figure>
</div>
<div class="gnav"><button type="button" class="gbtn" data-dir="-1" aria-label="Předchozí ukázka">←</button><button type="button" class="gbtn" data-dir="1" aria-label="Další ukázka">→</button></div>
</div></div></div></section>
<section class="band foam"><div class="wrap">
<div class="sec-head reveal"><h2>Co aplikace umí</h2><p class="lead">Postavená na stejném přístupu jako osobní příprava na pohovor a hra <a href="/#hra">Zvládneš pohovor?</a>, jen mnohem větší.</p></div>
<div class="feat-list">{_fl}</div></div></section>
<section class="band"><div class="wrap split eq">
<div class="reveal"><h2>PWA: aplikace bez App Storu</h2>
<p>Trenažér je <b>PWA aplikace</b> (progresivní webová aplikace). Nemusíš ji hledat v obchodě s aplikacemi a nezabírá v telefonu místo jako velké aplikace.</p>
<ul class="ticks"><li>Funguje na <b>iPhonu, iPadu i Androidu</b>, v telefonu i tabletu</li><li>Otevřeš odkaz, klepneš na „Přidat na plochu“ a máš ikonu jako u každé jiné aplikace</li><li>Otevírá se přes celou obrazovku, bez lišty prohlížeče</li><li>Aktualizuje se sama, vždycky máš nejnovější otázky</li></ul></div>
<div class="card reveal pricebox">
<span class="small">Cena aplikace</span><div class="num">499 Kč</div><p>Jednorázově, bez předplatného. Přesné podmínky přístupu budou zveřejněné při spuštění.</p>
<a class="btn btn-light" href="#upozornit">Upozornit na spuštění {ARROW}</a></div>
</div></section>
<section class="band foam" id="upozornit"><div class="wrap split">
<div class="reveal"><h2>Dej si poslat zprávu o spuštění</h2><p class="lead">Aplikace je ve vývoji. Nech mi e-mail a ozvu se, jakmile bude k dispozici.</p>
<p class="muted">Pokud tě pohovor čeká dřív, nečekej na aplikaci: <a href="/priprava-na-pohovor/">osobní příprava na pohovor</a> je k dispozici hned.</p></div>
<form class="form card reveal" data-form data-endpoint="" data-subject="Zájem o aplikaci Trenažér pohovorů" novalidate>
<label>E-mail <span class="req">*</span><input type="email" name="E-mail" autocomplete="email" required></label>
<label>Jméno<input type="text" name="Jméno" autocomplete="name"></label>
<label>Na co se chystáš?<select name="Situace"><option>První práce</option><option>Brigáda</option><option>Změna práce nebo oboru</option><option>Přijímačky na vysokou</option><option>Zatím nevím</option></select></label>
<label class="hp" aria-hidden="true">Nevyplňovat<input type="text" name="_gotcha" tabindex="-1" autocomplete="off"></label>
<label class="check"><input type="checkbox" name="souhlas" required> Souhlasím se zasláním e-mailu o spuštění aplikace.</label>
<button class="btn btn-primary" type="submit">Chci vědět o spuštění {ARROW}</button>
<p class="form-msg" role="status" aria-live="polite"></p></form>
</div></section>
{faq_html(APP_FAQ)}"""
page("/aplikace/", "Trenažér pohovorů: aplikace pro mobil a tablet | První práce",
 "Aplikace na přípravu na pohovor do mobilu a tabletu: simulace pohovoru podle situace a oboru, trénink nahlas, první dojem, životopis podle oboru. PWA za 499 Kč.",
 _app_body,
 ld=[{"@type": "SoftwareApplication", "name": "Trenažér pohovorů První práce", "applicationCategory": "EducationalApplication", "operatingSystem": "iOS, iPadOS, Android (PWA)", "description": "Aplikace pro přípravu na pracovní pohovor: simulace podle situace a oboru, trénink nahlas, první dojem a životopis podle oboru.", "publisher": {"@id": SITE + "/#org"}, "inLanguage": "cs",
      "offers": {"@type": "Offer", "price": "499", "priceCurrency": "CZK", "availability": "https://schema.org/PreOrder"}},
     crumbs_ld([("/", "Úvod"), ("/aplikace/", "Aplikace")]), faq_ld(APP_FAQ)], current="/aplikace/")

# ================================================================ SLUŽBY
def svc_block(id_, h, text, ticks, price, meta, href, btn):
    t = "".join(f"<li>{x}</li>" for x in ticks)
    return f'''<div class="svc" id="{id_}"><div class="reveal"><h2>{h}</h2>{text}<ul class="ticks">{t}</ul></div>
<aside class="box reveal"><div class="price">{price}</div><p class="muted small">{meta}</p><a class="btn btn-primary" href="{href}" style="width:100%">{btn}</a></aside></div>'''

page("/nase-sluzby/", "Služby: mentoring, příprava na pohovor, životopis | První práce",
 "Kariérní mentoring, příprava na pohovor, pohovor nanečisto, ústní pohovor na VŠ, životopis a motivační dopis, semináře pro SŠ a e-learning. Online po celé ČR.",
 phead([("/", "Úvod"), ("/nase-sluzby/", "Služby")], "Služby: od prvního kroku po podpis smlouvy",
  "Na prvním místě je to, co za tebe žádná AI neudělá: mentoring a příprava na pohovor. K tomu pomoc s dokumenty a semináře pro školy.", art=ILL_INTERVIEW.replace('id="ci"','id="ci2"').replace('#ci)','#ci2)')) +
 '<section class="band"><div class="wrap">' +
 svc_block("mentoring", "Kariérní mentoring / konzultace", "<p>Otevřený rozhovor o hledání práce, pohovorech, kariérním růstu, tvém potenciálu a talentu. Pro začínající i pokračující kariéru.</p>",
   ["Směr a plán dalších kroků", "Jak se odlišit od ostatních uchazečů", "Změna oboru, růst v práci"], "2 000 Kč", "1 h online", "/mentoring/", "Více o mentoringu") +
 svc_block("priprava-na-pohovor", "Příprava na pohovor od A do Z", "<p>Celý proces pohovoru s důrazem na samotný rozhovor. Na míru konkrétní pozici, pokud ji už máš.</p>",
   ["Otázky a jak na ně odpovídat", "První dojem a online pohovor", "30 min konzultace do 3 měsíců"], "3 000 Kč", "1 h 30 min online + 30 min do 3 měsíců", "/priprava-na-pohovor/", "Více o přípravě") +
 svc_block("pohovor-nanecisto", "Pohovor nanečisto", "<p>Simulace skutečného pohovoru a hned potom podrobná zpětná vazba k tvému výkonu.</p>",
   ["Průběh jako v reálu", "Zpětná vazba na obsah i projev", "Přizpůsobeno konkrétní pozici"], "3 000 Kč", "45–60 min + 30 min zpětná vazba, online", "/priprava-na-pohovor/#pohovor-nanecisto", "Více o pohovoru nanečisto") +
 svc_block("pohovor-na-vs", "Ústní pohovor na vysokou školu", "<p>Příprava na přijímací pohovor od začátku do konce, přizpůsobená konkrétní škole.</p>",
   ["Motivace ke studiu", "Typické otázky komise", "Projev a nervozita"], "2 500 Kč", "1 h 30 min online", "/priprava-na-pohovor/#pohovor-na-vysokou-skolu", "Více o přípravě na VŠ") +
 svc_block("zivotopis", "Životopis a motivační dopis", "<p>Chatbot napíše životopis, jaký má každý. Tady vznikne takový, který ukáže právě tebe, a naučíš se ho udržovat a upravit pro každou pozici.</p>",
   ["Životopis na míru (1 h + 20 min finalizace): 1 500 Kč", "Motivační dopis (30 min): 1 000 Kč", "Obojí v balíčku: 2 500 Kč"], "od 1 000 Kč", "online, ve skupině až 3 lidí sleva 30 % pro každého", "/kontakt/#objednat-cv", "Objednat") +
 svc_block("seminar", "Seminář pro 3. a 4. ročníky středních škol", "<p>Seminář „Být ready na novou životní etapu“ pro studenty i další zájemce. O hledání první práce, tvorbě životopisu a sebeprezentaci.</p>",
   ["45 minut", "Osobně ve škole nebo online", "Pro třídy i celé ročníky"], "dohodou", "Cena podle rozsahu a místa", "/kontakt/#objednat-seminar", "Poptat seminář") +
 svc_block("e-learning", "E-learning: Studentův průvodce galaxií První práce", "<p>Online prezentace pro studenty, kteří se chtějí zorientovat sami a svým tempem.</p>",
   ["Kde hledat práci", "Co do životopisu patří a co ne", "Online prezentace, komunikace, vzhled a time management"], "250 Kč", "přístup k online prezentaci", "/e-learning/", "Více o e-learningu") +
 '</div></section>' + cta("Nevíš, co vybrat?", "Napiš mi, v jaké jsi situaci, a doporučím ti, co ti pomůže nejvíc. Klidně jen jednu službu.", "/kontakt/", "Poradit se"),
 ld=[crumbs_ld([("/", "Úvod"), ("/nase-sluzby/", "Služby")])], current="/nase-sluzby/")

# ================================================================ CENÍK
def rows(items):
    r = []
    for s in items:
        r.append(f'<tr{' class="hl"' if s.get("hl") else ""}><td><strong>{s["name"]}</strong></td><td class="d">{s["dur"]}</td><td class="num">{s["price"]}</td></tr>')
    return "".join(r)
single = [dict(s, hl=s["key"] in ("pohovor", "nanecisto", "mentoring")) for s in SERVICES]
pk = [dict(name=n, dur=d, price=p, hl=h) for c, n, p, d, h in PACKAGES]
page("/cenik/", "Ceník: příprava na pohovor, mentoring, životopis | První práce",
 "Ceník První práce: mentoring 2 000 Kč/h, příprava na pohovor 3 000 Kč, pohovor nanečisto 3 000 Kč, balíčky od 2 500 Kč. Nejsem plátce DPH.",
 phead([("/", "Úvod"), ("/cenik/", "Ceník")], "Investice do tvé budoucí mzdy",
  "Čím líp budeš připravený, tím větší náskok máš před ostatními uchazeči. A co se naučíš, využiješ při každém dalším hledání práce. Ceny jsou konečné, nejsem plátce DPH.") +
 f'''<section class="band"><div class="wrap">
<div class="sec-head reveal"><h2>Jednotlivé služby</h2></div>
<table class="ptable reveal"><thead><tr><th>Služba</th><th>Rozsah</th><th class="num">Cena</th></tr></thead><tbody>{rows(single)}</tbody></table>
<div class="sec-head reveal" style="margin-top:72px"><h2>Zvýhodněné balíčky</h2><p class="lead">Zvýrazněné balíčky obsahují pohovor nanečisto, tedy trénink, který ti dá největší jistotu.</p></div>
<table class="ptable reveal"><thead><tr><th>Balíček</th><th>Obsah</th><th class="num">Cena</th></tr></thead><tbody>{rows(pk)}</tbody></table>
<div class="cards" style="margin-top:48px">
<div class="card reveal"><h3>Sleva 30 % pro partu</h3><p class="muted">Životopis, motivační dopis, přípravu na pohovor i balíčky 1B–4B můžete absolvovat až ve třech. Každý dostane slevu 30 %.</p></div>
<div class="card reveal"><h3>Jak objednat</h3><p class="muted">Vyplň <a href="/kontakt/">formulář</a> a vyber službu. Ozvu se ti s termínem. Platí se až po domluvě.</p></div>
<div class="card reveal"><h3>Aplikace Trenažér pohovorů</h3><p class="muted">Příprava na pohovor v mobilu a tabletu za 499 Kč jednorázově. Právě ji připravuji. <a href="/aplikace/">Víc o aplikaci</a></p></div>
<div class="card reveal"><h3>Máš leták s promo kódem?</h3><p class="muted">Kód k e-learningu uplatníš na <a href="/e-learning/#kod">stránce e-learningu</a> a přístup dostaneš zdarma.</p></div>
</div></div></section>
{cta("Vyber si a ozvi se.", "Nevíš, jestli stačí jedna služba, nebo se vyplatí balíček? Napiš mi, poradím.", "/kontakt/", "Objednat")}''',
 ld=[crumbs_ld([("/", "Úvod"), ("/cenik/", "Ceník")])], current="/cenik/")

# ================================================================ O MNĚ
page("/o-nas/", "O mně: Nela Mizera, kariérní mentorka | První práce",
 "Nela Mizera, MBA: 14 let praxe, přes 10 let vlastního náboru do týmů. Proč vznikla První práce a jak pomáhá absolventům i lidem, kteří mění práci.",
 phead([("/", "Úvod"), ("/o-nas/", "O mně")], "Jsem převozník na břeh práce",
  "Jmenuji se Nela Mizera. Přes deset let jsem vybírala lidi do svých týmů. Teď pomáhám uchazečům, aby z pohovoru odcházeli s nabídkou.") +
 f'''<section class="band"><div class="wrap about">
<div class="portrait reveal"><picture><source srcset="/assets/img/nela-480.webp 480w, /assets/img/nela-800.webp 800w" sizes="(max-width:860px) 90vw, 40vw" type="image/webp"><img src="/assets/img/nela-800.jpg" srcset="/assets/img/nela-480.jpg 480w, /assets/img/nela-800.jpg 800w" sizes="(max-width:860px) 90vw, 40vw" width="800" height="1421" alt="Nela Mizera, kariérní mentorka a zakladatelka První práce" loading="lazy"></picture><div><b>Nela Mizera, MBA</b><span>mentorka a zakladatelka První práce</span></div></div>
<div class="reveal"><h2>Čtrnáct let na druhé straně stolu</h2>
<p>Prošla jsem obchodem, vedením týmů v call centru, back office, řízením reklamací i krizovým a procesním řízením v IT. Dnes vedu advokátní kancelář.</p>
<p>Víc než deset let jsem aktivně nabírala lidi. Zhruba 70 % uchazečů byli čerství absolventi středních a vysokých škol, bez praxe nebo jen s malou. Většina z nich neuspěla. Ne proto, že by nebyli šikovní, ale kvůli slabému životopisu, nejisté komunikaci, nevhodnému oblečení nebo nepřipravenosti na pohovor. Mnozí by přitom byli skvělí kolegové.</p>
<p>A netýká se to jen absolventů. Stejné chyby dělají uchazeči v každém věku.</p></div>
</div></section>
<section class="band foam"><div class="wrap">
<div class="sec-head reveal"><h2>Proč První práce</h2><p class="lead">Ve škole tě naučí spoustu věcí, ale jak najít práci a obstát u pohovoru, mezi nimi není. Chci ti předat praktické know-how, které jsem nasbírala, a ulehčit ti jeden z nejdůležitějších kroků v životě.</p></div>
<div class="cards">
<div class="card reveal"><h3>První dojem počítá dvakrát</h3><p class="muted">Personalista má na tebe málo času. Proto se trénují právě ty minuty, které rozhodují.</p></div>
<div class="card reveal"><h3>Tvůj úspěch je moje motivace</h3><p class="muted">Získat práci je milník jako maturita nebo státnice. Chci, abys ten pocit zažil co nejdřív.</p></div>
<div class="card reveal"><h3>Pro každý věk</h3><p class="muted">Pomáhám absolventům i lidem, kteří mění práci po letech. Klientům je od 20 do 60 a víc.</p></div>
</div></div></section>
{cta("Udělej první krok.", "Napiš mi, co řešíš. Na mentoringu nebo přípravě na pohovor se ukáže, jak se dostat tam, kam chceš.")}''',
 ld=[crumbs_ld([("/", "Úvod"), ("/o-nas/", "O mně")])], current="/o-nas/", ogtype="profile")

# ================================================================ KONTAKT
opts = "".join(f'<option data-key="{k}">{n}</option>' for k, n in [
 ("pohovor", "Příprava na pohovor od A do Z (3 000 Kč)"), ("nanecisto", "Pohovor nanečisto (3 000 Kč)"),
 ("balicek", "Balíček: příprava + pohovor nanečisto (5 500 Kč)"), ("mentoring", "Kariérní mentoring (2 000 Kč)"),
 ("vs", "Ústní pohovor na VŠ (2 500 Kč)"), ("cv", "Životopis / motivační dopis"), ("seminar", "Seminář pro střední školu"),
 ("jine", "Jiný balíček / nevím, poraď mi")])
page("/kontakt/", "Kontakt a objednávka služeb | První práce",
 "Objednej si přípravu na pohovor, pohovor nanečisto nebo mentoring. Napiš na prvniprace@gmail.com nebo vyplň formulář. Online po celé ČR.",
 phead([("/", "Úvod"), ("/kontakt/", "Kontakt")], "Napiš mi, kam míříš",
  "Vyplň formulář a vyber službu. Ozvu se ti s termínem, který ti vyhovuje.") +
 f'''<section class="band" id="objednavka"><div class="wrap contact">
<form class="form reveal" data-form data-endpoint="" data-subject="Objednávka z webu prvniprace.cz" novalidate>
<div class="row"><label>Jméno a příjmení <span class="req">*</span><input type="text" name="Jméno" autocomplete="name" required></label>
<label>E-mail <span class="req">*</span><input type="email" name="E-mail" autocomplete="email" required></label></div>
<div class="row"><label>Telefon<input type="tel" name="Telefon" autocomplete="tel"></label>
<label>Služba<select name="Služba">{opts}</select></label></div>
<label>Kdy tě pohovor čeká a na jakou pozici?<textarea name="Zpráva" placeholder="Např. příští týden pohovor na juniorní pozici v marketingu…"></textarea></label>
<label>Odkud o První práci víš?<select name="Zdroj"><option>Vyhledávání na internetu</option><option>Sociální sítě</option><option>Doporučení</option><option>Přednáška nebo leták ve škole</option><option>Leták</option><option>Jinak</option></select></label>
<label class="hp" aria-hidden="true">Nevyplňovat<input type="text" name="_gotcha" tabindex="-1" autocomplete="off"></label>
<label class="check"><input type="checkbox" name="souhlas" required> Souhlasím se zpracováním osobních údajů pro vyřízení poptávky.</label>
<button class="btn btn-primary" type="submit" data-magnet>Odeslat poptávku {ARROW}</button>
<p class="form-msg" role="status" aria-live="polite"></p>
</form>
<div class="info">
<div class="card reveal"><b>E-mail</b><a href="mailto:{EMAIL}" style="font-size:20px;font-weight:700">{EMAIL}</a></div>
<div class="card reveal"><b>Kde</b>Sídlím v Praze, ale většinou pracuji online: Teams, Google Meet, Skype nebo WhatsApp.</div>
<div class="card reveal"><b>Fakturační údaje</b>Nela Mizera · IČO 76163806 · nejsem plátce DPH</div>
<div class="soc reveal" style="margin:0"><a href="{FB}" aria-label="Facebook" style="background:var(--foam)">{ICON["fb"]}</a><a href="{IG}" aria-label="Instagram" style="background:var(--foam)">{ICON["ig"]}</a><a href="{LI}" aria-label="LinkedIn" style="background:var(--foam)">{ICON["li"]}</a></div>
</div></div></section>''',
 ld=[crumbs_ld([("/", "Úvod"), ("/kontakt/", "Kontakt")]), {"@type": "ContactPage", "url": SITE + "/kontakt/", "about": {"@id": SITE + "/#org"}}], current="/kontakt/")

# ================================================================ E-LEARNING
page("/e-learning/", "E-learning: Studentův průvodce galaxií První práce | První práce",
 "Online e-learning pro studenty: kde hledat práci, co patří do životopisu, jak se prezentovat online i osobně. Přístup za 250 Kč, s promo kódem z letáku zdarma.",
 phead([("/", "Úvod"), ("/nase-sluzby/", "Služby"), ("/e-learning/", "E-learning")], "Studentův průvodce galaxií První práce",
  "Online prezentace pro studenty, kteří se chtějí v hledání první práce zorientovat sami a svým tempem.",
  f'<div class="btns"><a class="btn btn-primary" href="/kontakt/" data-magnet>Koupit za 250 Kč {ARROW}</a><a class="btn btn-ghost" href="#kod">Mám promo kód</a></div>', ILL_GALAXY) +
 f'''<section class="band"><div class="wrap split">
<div class="reveal"><h2>Co se dozvíš</h2><ul class="ticks"><li>Kde hledat práci a jak využít doporučení</li><li>Co do životopisu patří a co tam nemá co dělat</li><li>Jak se prezentovat online</li><li>Komunikace s firmou od první zprávy</li><li>Vzhled: modelkou být nemusíš, ale na prvním dojmu záleží</li><li>Time management jako klíčová dovednost</li></ul>
<p class="muted">E-learning je dobrý start. Pokud tě čeká konkrétní pohovor, víc ti pomůže <a href="/priprava-na-pohovor/">osobní příprava</a>.</p></div>
<div class="card reveal" id="kod"><h2 style="font-size:28px">Mám leták s promo kódem</h2><p class="muted">Vyplň údaje a kód z letáku. Odkaz na e-learning ti pošlu e-mailem zdarma.</p>
<form class="form" data-form data-endpoint="" data-subject="Promo kód e-learning" novalidate>
<div class="row"><label>Jméno a příjmení <span class="req">*</span><input type="text" name="Jméno" autocomplete="name" required></label><label>E-mail <span class="req">*</span><input type="email" name="E-mail" autocomplete="email" required></label></div>
<div class="row"><label>Telefon<input type="tel" name="Telefon" autocomplete="tel"></label><label>Škola<input type="text" name="Škola"></label></div>
<label>Promo kód <span class="req">*</span><input type="text" name="Kód" required autocapitalize="characters"></label>
<label>Zpráva<textarea name="Zpráva" style="min-height:90px"></textarea></label>
<label class="hp" aria-hidden="true">Nevyplňovat<input type="text" name="_gotcha" tabindex="-1" autocomplete="off"></label>
<label class="check"><input type="checkbox" name="souhlas" required> Souhlasím se zpracováním osobních údajů pro vyřízení objednávky.</label>
<button class="btn btn-primary" type="submit">Uplatnit kód {ARROW}</button><p class="form-msg" role="status" aria-live="polite"></p></form></div>
</div></section>''',
 ld=[crumbs_ld([("/", "Úvod"), ("/nase-sluzby/", "Služby"), ("/e-learning/", "E-learning")]),
     {"@type": "Course", "name": "Studentův průvodce galaxií První práce", "description": "Online e-learning o hledání první práce, životopisu a sebeprezentaci.", "provider": {"@id": SITE + "/#org"}, "inLanguage": "cs",
      "offers": {"@type": "Offer", "price": "250", "priceCurrency": "CZK", "category": "Paid"}, "hasCourseInstance": {"@type": "CourseInstance", "courseMode": "online"}}], current="/nase-sluzby/")

# ================================================================ 404
page("/404/", "Stránka nenalezena | První práce", "Tahle stránka neexistuje.",
 phead([("/", "Úvod"), ("/404/", "404")], "Tady žádný břeh není", "Stránka, kterou hledáš, neexistuje nebo se přestěhovala.",
  f'<div class="btns"><a class="btn btn-primary" href="/">Zpět na úvod {ARROW}</a><a class="btn btn-ghost" href="/kontakt/">Kontakt</a></div>'))
OUT["/404/"] = OUT["/404/"].replace('content="index, follow, max-image-preview:large"', 'content="noindex"')

# ================================================================ zápis
def write(root, rel_links):
    if os.path.exists(root): shutil.rmtree(root)
    shutil.copytree("src/assets", f"{root}/assets")
    for path, html in OUT.items():
        fn = "404.html" if path == "/404/" else (path.strip("/") + "/index.html" if path != "/" else "index.html")
        depth = fn.count("/")
        if rel_links:
            pre = "../" * depth or "./"
            def fix(m):
                attr, u = m.group(1), m.group(2)
                if u.startswith("//"): return m.group(0)
                p, _, h = u.partition("#")
                p = p.lstrip("/")
                if p and not os.path.splitext(p.rstrip("/"))[1]: p = p + ("" if p.endswith("/") else "/") + "index.html"
                if p == "": p = "index.html"
                return f'{attr}="{pre}{p}{"#" + h if h else ""}"'
            html = re.sub(r'(href|src)="(/[^"]*)"', fix, html)
            import base64
            html = re.sub(r'<source[^>]*>', '', html)
            html = re.sub(r' (srcset|sizes)="[^"]*"', '', html)
            def inl(m):
                f = m.group(1)
                if f.startswith("nela-"): f = "nela-480.webp"
                ext = f.rsplit(".", 1)[1]; mt = {"png": "image/png", "jpg": "image/jpeg", "webp": "image/webp"}[ext]
                return 'src="data:' + mt + ';base64,' + base64.b64encode(open("src/assets/img/" + f, "rb").read()).decode() + '"'
            html = re.sub(r'src="(?:\.\./|\./)*assets/img/([^"]+)"', inl, html)
        os.makedirs(os.path.dirname(f"{root}/{fn}") or root, exist_ok=True)
        open(f"{root}/{fn}", "w").write(html)
    if not rel_links:
        urls = [p for p in OUT if p != "/404/"]
        pr = {"/aplikace/": "0.8", "/": "1.0", "/priprava-na-pohovor/": "0.9", "/mentoring/": "0.9", "/zmena-prace/": "0.9"}
        sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(
            f"  <url><loc>{SITE}{u}</loc><lastmod>2026-12-09</lastmod><priority>{pr.get(u, '0.7')}</priority></url>\n" for u in urls) + "</urlset>\n"
        open(f"{root}/sitemap.xml", "w").write(sm)
        open(f"{root}/robots.txt", "w").write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
        open(f"{root}/.htaccess", "w").write("""# Vynucení HTTPS a www
RewriteEngine On
RewriteCond %{HTTPS} off [OR]
RewriteCond %{HTTP_HOST} !^www\\. [NC]
RewriteRule ^ https://www.prvniprace.cz%{REQUEST_URI} [L,R=301]

# Staré adresy -> nové (zachová SEO hodnotu)
Redirect 301 /kopie-z-nase-sluzby/ https://www.prvniprace.cz/nase-sluzby/

ErrorDocument 404 /404.html
DirectoryIndex index.html

<IfModule mod_expires.c>
ExpiresActive On
ExpiresByType text/css "access plus 1 year"
ExpiresByType application/javascript "access plus 1 year"
ExpiresByType image/svg+xml "access plus 1 year"
ExpiresByType image/png "access plus 1 year"
ExpiresByType text/html "access plus 0 seconds"
</IfModule>
<IfModule mod_deflate.c>
AddOutputFilterByType DEFLATE text/html text/css application/javascript image/svg+xml application/json
</IfModule>
""")
        open(f"{root}/_redirects", "w").write("/kopie-z-nase-sluzby/  /nase-sluzby/  301\n")
        open(f"{root}/CNAME", "w").write("www.prvniprace.cz\n")
        open(f"{root}/.nojekyll", "w").write("")
        os.makedirs(f"{root}/kopie-z-nase-sluzby", exist_ok=True)
        open(f"{root}/kopie-z-nase-sluzby/index.html", "w").write(f'''<!DOCTYPE html>
<html lang="cs"><head><meta charset="utf-8"><title>Přesměrování na Služby | První práce</title>
<meta name="robots" content="noindex"><link rel="canonical" href="{SITE}/nase-sluzby/">
<meta http-equiv="refresh" content="0; url=/nase-sluzby/"></head>
<body><p>Stránka se přestěhovala na <a href="/nase-sluzby/">Služby</a>.</p></body></html>
''')

write("dist", False)
write("preview", True)
print("ok", len(OUT), "stránek")
