# První práce: web prvniprace.cz

Web [www.prvniprace.cz](https://www.prvniprace.cz): kariérní mentoring, příprava na pohovor a pohovor nanečisto pro první práci i změnu práce. Nela Mizera, MBA.

Statický web generovaný skriptem `build.py` (HTML, CSS, JS, bez frameworku). Animace: GSAP (ScrollTrigger, SplitText) a Lenis, efekty podle React Bits převedené do čistého JS.

## Struktura

| Cesta | Co to je |
|---|---|
| `build.py` | Generátor všech stránek, textů, SEO a strukturovaných dat. Texty se upravují tady. |
| `game_data.py` | Otázky a odpovědi hry „Zvládneš pohovor?“ |
| `src/assets/` | CSS, JS, obrázky, knihovny (GSAP, Lenis) |
| `tools/check_seo.py` | SEO kontrola: titulky, popisky, canonical, H1, alt, JSON-LD, sitemap, odkazy a kotvy |
| `.github/workflows/web.yml` | Automatická kontrola a nasazení na GitHub Pages |
| `docs/aplikace-trenazer.md` | Podklad pro placenou aplikaci Trenažér pohovorů |
| `dist/` | Hotový web k nahrání (vzniká při sestavení, není v gitu) |

## Práce na webu

```bash
npm ci              # jednou: nainstaluje kontrolu HTML
npm run check       # sestaví web do dist/ a spustí všechny kontroly
python3 -m http.server -d dist 8000   # náhled na http://localhost:8000
```

## Jak funguje nasazení

Web běží zdarma na **GitHub Pages** s doménou `www.prvniprace.cz` (soubor `CNAME` vzniká při sestavení). Doména je registrovaná u Wedosu a DNS záznamy míří na GitHub.

Každý push do větve `main` spustí na GitHubu:

1. **Sestavení** webu (`build.py` → `dist/`)
2. **Kontrolu HTML** (html-validate)
3. **SEO kontrolu** (`tools/check_seo.py`)
4. **Lighthouse**: SEO aspoň 95, přístupnost aspoň 90, jinak se nic nenasadí
5. **Nasazení na GitHub Pages** (jen když všechno projde)

Pull request projde kontrolou, ale nenasadí se.

### DNS u Wedosu (doména prvniprace.cz)

| Název | Typ | Hodnota |
|---|---|---|
| (prázdné) | A | 185.199.108.153, 185.199.109.153, 185.199.110.153, 185.199.111.153 |
| (prázdné) | AAAA | 2606:50c0:8000::153, 2606:50c0:8001::153, 2606:50c0:8002::153, 2606:50c0:8003::153 |
| www | CNAME | mizera-app.github.io |

V **Settings → Pages** je zdroj „GitHub Actions“, vlastní doména `www.prvniprace.cz` a zapnuté „Enforce HTTPS“.

Po spuštění: v **Google Search Console** odeslat `https://www.prvniprace.cz/sitemap.xml`.

## Než web spustíš

- [ ] Doplnit plné znění referencí (Lenka Pavlíčková, Michael Zlatuška) v `build.py`
- [ ] Formuláře: do `data-endpoint` doplnit adresu služby pro odesílání (Formspree, Web3Forms nebo PHP skript na Wedosu). Bez ní se otevře e-mail s předvyplněnou zprávou.
- [ ] Projít otázky ve hře (`game_data.py`)
- [ ] Pokud se přidá měření návštěvnosti: lišta pro souhlas s cookies
