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
| `.github/workflows/web.yml` | Automatická kontrola a nasazení na Wedos |
| `docs/aplikace-trenazer.md` | Podklad pro placenou aplikaci Trenažér pohovorů |
| `dist/` | Hotový web k nahrání (vzniká při sestavení, není v gitu) |

## Práce na webu

```bash
npm ci              # jednou: nainstaluje kontrolu HTML
npm run check       # sestaví web do dist/ a spustí všechny kontroly
python3 -m http.server -d dist 8000   # náhled na http://localhost:8000
```

## Jak funguje nasazení

Každý push do větve `main` spustí na GitHubu:

1. **Sestavení** webu (`build.py` → `dist/`)
2. **Kontrolu HTML** (html-validate)
3. **SEO kontrolu** (`tools/check_seo.py`)
4. **Lighthouse**: SEO a přístupnost musí mít aspoň 95 a 90 bodů, jinak se nic nenasadí
5. **Nahrání na Wedos přes FTP** (jen když všechno projde)

Pull request projde kontrolou, ale nenasadí se.

### Nastavení na GitHubu (jednou)

V repozitáři **Settings → Secrets and variables → Actions**:

| Typ | Název | Hodnota |
|---|---|---|
| Secret | `WEDOS_FTP_SERVER` | adresa FTP serveru, např. `123456.w78.wedos.net` (z e-mailu o zřízení hostingu nebo z administrace Wedos) |
| Secret | `WEDOS_FTP_USER` | FTP uživatel, např. `w123456` |
| Secret | `WEDOS_FTP_PASSWORD` | heslo k FTP |
| Variable (nepovinné) | `WEDOS_FTP_DIR` | cílová složka. Výchozí `www/`. Když na hostingu běží víc domén: `www/domains/prvniprace.cz/` |
| Variable (nepovinné) | `WEDOS_FTP_PROTOCOL` | výchozí `ftps`. Když spojení selže, zkus `ftp`. |

V **Settings → Environments** založ prostředí `produkce`. Můžeš v něm zapnout „Required reviewers“, pak se nasazení spustí až po tvém kliknutí.

### Wedos (jednou)

1. Webhosting pro `prvniprace.cz` (pokud ještě není) a zapnuté **SSL certifikát (Let's Encrypt)**. Soubor `.htaccess` přesměrovává na `https://www.`.
2. DNS domény `prvniprace.cz` nasměrovat na webhosting (záznamy A/AAAA pro `prvniprace.cz` a `www`). **Záznamy MX a pošty neměnit**, jinak přestane chodit e-mail.
3. Po prvním nasazení zkontrolovat web a v **Google Search Console** odeslat `https://www.prvniprace.cz/sitemap.xml`.

## Než web spustíš

- [ ] Doplnit plné znění referencí (Lenka Pavlíčková, Michael Zlatuška) v `build.py`
- [ ] Formuláře: do `data-endpoint` doplnit adresu služby pro odesílání (Formspree, Web3Forms nebo PHP skript na Wedosu). Bez ní se otevře e-mail s předvyplněnou zprávou.
- [ ] Projít otázky ve hře (`game_data.py`)
- [ ] Pokud se přidá měření návštěvnosti: lišta pro souhlas s cookies
