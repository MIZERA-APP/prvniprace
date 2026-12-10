#!/usr/bin/env python3
"""SEO a obsahová kontrola vygenerovaného webu v dist/. Selže (exit 1), když najde chybu."""
import json, re, sys, pathlib
from html.parser import HTMLParser

ROOT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "dist")
SITE = "https://www.prvniprace.cz"
errors, warns = [], []

class P(HTMLParser):
    def __init__(s):
        super().__init__(); s.title = ""; s.in_title = False; s.meta = {}; s.links = []; s.h1 = 0; s.imgs = []; s.ld = []; s.in_ld = False; s.buf = ""; s.hrefs = []; s.lang = None; s.ids = set()
    def handle_starttag(s, t, a):
        a = dict(a)
        if "id" in a: s.ids.add(a["id"])
        if t == "html": s.lang = a.get("lang")
        if t == "title": s.in_title = True
        if t == "meta": s.meta[a.get("name") or a.get("property")] = a.get("content", "")
        if t == "link": s.links.append(a)
        if t == "h1": s.h1 += 1
        if t == "img": s.imgs.append(a)
        if t == "a" and "href" in a: s.hrefs.append(a["href"])
        if t == "script" and a.get("type") == "application/ld+json": s.in_ld = True; s.buf = ""
    def handle_endtag(s, t):
        if t == "title": s.in_title = False
        if t == "script" and s.in_ld: s.in_ld = False; s.ld.append(s.buf)
    def handle_data(s, d):
        if s.in_title: s.title += d
        if s.in_ld: s.buf += d

pages = sorted(ROOT.rglob("*.html"))
titles, descs = {}, {}
for f in pages:
    rel = "/" + str(f.relative_to(ROOT)).replace("index.html", "")
    p = P(); p.feed(f.read_text("utf-8"))
    E = lambda m: errors.append(f"{rel}: {m}")
    W = lambda m: warns.append(f"{rel}: {m}")
    if p.lang != "cs": E("chybí lang=cs")
    t = p.title.strip()
    if not t: E("chybí <title>")
    elif len(t) > 70: W(f"titulek má {len(t)} znaků (Google zobrazí ~60–65)")
    titles.setdefault(t, []).append(rel)
    d = p.meta.get("description", "")
    if not d and "refresh" not in f.read_text("utf-8")[:600]: E("chybí meta description")
    elif f.name != "404.html" and "refresh" not in f.read_text("utf-8")[:600] and not 70 <= len(d) <= 165: W(f"meta description má {len(d)} znaků (ideál 120–160)")
    descs.setdefault(d, []).append(rel)
    if f.name == "404.html":
        if "noindex" not in p.meta.get("robots", ""): E("404 musí mít noindex")
        continue
    if "refresh" in f.read_text("utf-8")[:600] and "noindex" in p.meta.get("robots", ""):
        continue  # přesměrování ze staré adresy
    can = [l for l in p.links if l.get("rel") == "canonical"]
    if len(can) != 1: E("musí mít právě jeden canonical")
    elif can[0]["href"] != SITE + rel: E(f"canonical {can[0]['href']} ≠ {SITE + rel}")
    for k in ("og:title", "og:description", "og:image", "og:url"):
        if not p.meta.get(k): E(f"chybí {k}")
    if p.h1 != 1: E(f"má {p.h1}× <h1> (musí být 1)")
    for i in p.imgs:
        if "alt" not in i: E(f"obrázek bez alt: {i.get('src')}")
    if not p.ld: E("chybí strukturovaná data JSON-LD")
    for raw in p.ld:
        try: json.loads(raw)
        except Exception as ex: E(f"neplatné JSON-LD: {ex}")
    for h in p.hrefs:
        if h.startswith("/") and not h.startswith("//"):
            path, _, frag = h.partition("#")
            target = ROOT / path.lstrip("/") / "index.html" if path.endswith("/") else ROOT / path.lstrip("/")
            if not target.exists(): E(f"nefunkční odkaz {h}")
            elif frag and target != f:  # kotva na jiné stránce
                q = P(); q.feed(target.read_text("utf-8"))
                if frag not in q.ids and not frag.startswith("objednat-"): E(f"neexistující kotva {h}")
        elif h.startswith("#") and len(h) > 1 and h[1:] not in p.ids and not h[1:].startswith("objednat-"):
            E(f"neexistující kotva {h}")

for t, r in titles.items():
    if len(r) > 1: errors.append(f"duplicitní titulek „{t}“: {', '.join(r)}")
for d, r in descs.items():
    if len(r) > 1 and d: errors.append(f"duplicitní description: {', '.join(r)}")

sm = (ROOT / "sitemap.xml").read_text("utf-8") if (ROOT / "sitemap.xml").exists() else ""
for f in pages:
    if f.name == "404.html" or "http-equiv=\"refresh\"" in f.read_text("utf-8"): continue
    url = SITE + "/" + str(f.relative_to(ROOT)).replace("index.html", "")
    if f"<loc>{url}</loc>" not in sm: errors.append(f"sitemap neobsahuje {url}")
if "Sitemap:" not in (ROOT / "robots.txt").read_text("utf-8"): errors.append("robots.txt neodkazuje na sitemap")

for w in warns: print("⚠️ ", w)
for e in errors: print("❌", e)
print(f"\n{len(pages)} stránek, {len(errors)} chyb, {len(warns)} upozornění")
sys.exit(1 if errors else 0)
