# Trenažér pohovorů První práce: podklad pro aplikaci

Pracovní dokument. Stav: návrh k diskusi, 10. 12. 2026.

## 1. Proč a pro koho

**Cíl:** placená aplikace, ve které se člověk připraví na pohovor sám, svým tempem. Má vydělávat i bez Nelina času a přivádět zákazníky na osobní služby (pohovor nanečisto, příprava, mentoring).

**Pro koho:**
- studenti a absolventi před první prací nebo brigádou
- lidé, kteří mění práci nebo obor (30–60+)
- uchazeči o vysokou školu (ústní přijímačky)

**Pozice vůči hlavní myšlence webu („pohovor za tebe AI neudělá“):** aplikace není náhrada člověka, je to **trenažér**. V aplikaci se člověk naučí pravidla a vyzkouší si situace. Naostro, vlastními slovy a se zpětnou vazbou na projev to natrénuje s Nelou. Každý výsledek v aplikaci k tomu přirozeně vede.

## 2. Model a cena

| Úroveň | Cena | Co obsahuje |
|---|---|---|
| Zdarma | 0 Kč | Hra „Zvládneš pohovor?“ na webu (4 pohovory × 6 otázek) |
| Trenažér | 499 Kč jednorázově, přístup na 3 měsíce | Celá aplikace (viz níže) |
| Trenažér + Nela | 499 Kč se odečte z ceny | Kdo si do 3 měsíců objedná přípravu nebo pohovor nanečisto, má 499 Kč dolů |

K rozhodnutí: přístup na 3 měsíce, nebo navždy? Tři měsíce pokryjí jedno hledání práce a dají důvod koupit znovu při příští změně.

## 3. Funkce

### Verze 1 (start)
1. **Výběr situace:** první práce, brigáda, změna práce, změna oboru, návrat po rodičovské, vysoká škola. Volitelně obor (kancelář, obchod, IT, zdravotnictví, gastro, výroba, veřejná správa).
2. **Banka otázek:** cílově 200+ otázek. Každá má 3–4 odpovědi (všechny znějí rozumně), skryté bodování ve 4 oblastech (konkrétnost, motivace, sebejistota, upřímnost), vysvětlení ke každé odpovědi a doplňující otázky.
3. **Režimy:**
   - *Simulace pohovoru:* 8–10 otázek, časový limit, reakce personalisty, rozbor na konci (jako hra na webu, jen delší)
   - *Trénink po tématech:* motivace, slabé stránky, mzda, odchod z práce, otázky na konec, záludné otázky
   - *Moje slabá místa:* aplikace si pamatuje chyby a dává je znovu
4. **Mluvený trénink:** aplikace položí otázku, člověk odpoví nahlas, nahraje se a pak si nahrávku pustí vedle vzorové odpovědi a checklistu („Řekl jsem příklad? Zmínil jsem firmu? Bylo to pod 2 minuty?“). Nahrávky zůstávají jen v telefonu.
5. **Tahák na poslední večer:** co si zjistit o firmě, co si vzít, oblečení, online pohovor (kamera, světlo, zvuk), 5 otázek na konec pohovoru.
6. **Přehled pokroku:** úspěšnost podle oblastí, počet odehraných simulací, doporučení „Na čem zapracovat“.

### Verze 2 (později)
- Příprava na konkrétní inzerát: uživatel vloží text inzerátu a aplikace vybere nejpravděpodobnější otázky. Pozor na náklady a přesnost, pokud by šlo o AI.
- Kurz „Životopis krok za krokem“
- Firemní a školní licence (střední školy, úřady práce): navazuje na semináře pro SŠ

## 4. Obsah: hlavní práce

Obsah je nejdražší a nejcennější část. Každá otázka musí projít Nelinou kontrolou, protože ponese její jméno.

**Struktura jedné otázky** (stejná jako `game_data.py` na webu, takže hru i aplikaci jde plnit ze stejné databáze):

```json
{
  "id": "zmena-odchod-01",
  "situace": ["zmena-prace", "zmena-oboru"],
  "tema": "odchod z práce",
  "obtiznost": 3,
  "otazka": "Proč odcházíte z dosavadní práce?",
  "odpovedi": [
    { "text": "…", "body": { "konkretnost": 2, "motivace": 1, "sebejistota": 2, "uprimnost": 2 },
      "vysvetleni": "…", "doplnujici": "zmena-odchod-01b" }
  ],
  "tip": "Mluv o tom, kam jdeš, ne od čeho utíkáš."
}
```

**Plán obsahu pro start:** 6 situací × 20 otázek = 120 otázek a 40 doplňujících. Rozdělení podle témat: představení, motivace a firma, zkušenosti a praxe, slabiny a chyby, situační otázky, mzda, odchod a změna, otázky na konec.

**Postup:** Claude navrhne otázky a odpovědi po dávkách (po 20), Nela je projde a opraví, schválené jdou do databáze.

## 5. Technické řešení

- **PWA** (stejně jako Revma deník nebo Masters of Rock app): funguje v prohlížeči i jako ikona na ploše, bez App Store a Google Play a bez jejich 15–30% provize.
- **Přihlášení a data:** Supabase (účty, uložené výsledky, kdo zaplatil).
- **Platby:** platební brána s českými kartami a převody (GoPay nebo Comgate, případně Stripe). Po zaplacení webhook (Supabase Edge Function) odemkne účet na 3 měsíce a pošle slevový kód na osobní služby.
- **Obsah:** otázky v databázi, aby šly doplňovat bez nového nasazení.
- **Adresa:** `app.prvniprace.cz` (subdoména), web zůstává `www.prvniprace.cz`.

## 6. Právo a provoz (ke kontrole v kanceláři)

- Obchodní podmínky pro digitální obsah: odstoupení od smlouvy do 14 dnů a souhlas se zahájením plnění před uplynutím lhůty.
- GDPR: jaké údaje se ukládají (e-mail, výsledky), zpracovatelé (Supabase, platební brána), nahrávky hlasu jen v zařízení.
- Fakturace: neplátce DPH. Doklad k platbě generuje platební brána nebo fakturační nástroj.

## 7. Jak poznáme, že to funguje

- konverze hra na webu → nákup aplikace (cíl: 2–4 %)
- podíl kupujících, kteří si pak objednají osobní službu
- dokončené simulace na uživatele a hodnocení „pomohlo mi to“

## 8. Další kroky

1. Rozhodnout: cena, délka přístupu, název aplikace.
2. Claude připraví prvních 20 otázek pro „změnu práce“ k Nelině kontrole.
3. Klikací prototyp (bez plateb) na `app.prvniprace.cz` k vyzkoušení s pár lidmi.
4. Platby, podmínky, spuštění.
