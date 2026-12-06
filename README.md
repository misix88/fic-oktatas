# FIC oktatási térkép – Budapest FIR (GND–9500 ft) – termékváltozat

Élő oldal: https://bryellecollection.com/fic/ · Oktatási segédlet, műveleti használatra nem alkalmas.

## Termékváltozat – NEM élesített

Ez a tároló a FIC térkép eladásra szánt, továbbfejlesztett változata. **Nincs Cloudflare-kapcsolata, semmi nem élesedik belőle automatikusan.**
Az élő oldal (bryellecollection.com/fic) külön tárolóból (`misix88/fic-terkep`) megy, és csak Kelvin kifejezett kérésére frissül.
A Worker neve itt `fic-oktatas`, hogy egy véletlen telepítés se írja felül az élő `fic-proxy` Workert.

Szabályok:
- Belső dokumentum (LoA, belső utasítás) tartalma, azonosítója vagy revíziója nem kerülhet a tárolóba; csak a térképen felhasznált adat.
- Minden tananyag-állítás hivatalos forrásra (AIP, SERA, ICAO, EASA) hivatkozik (`public/tananyag.js`).
- Terminológia: „ellenőrzött / nem ellenőrzött légtér”.

Helyi próba: `cd public && SRVDIR=. python3 ../tests/srv3.py` → http://localhost:8791

## Mappák

| Mappa | Tartalom |
|---|---|
| `public/` | Az oldal (index.html, repterek, frekvenciák, lajstrom, adatfájlok). Ez a munkapéldány is. |
| `src/worker.js` | Worker: API-k (közös mentés, kvíz, forgalom, időjárás, AIRAC-figyelő) és az oldal kiszolgálása `/fic/` alatt. |
| `tools/` | Generátorszkriptek (Python). A régi munkakönyvtár-útvonalakat (`cf/fic-terkep/`, `/home/claude/work/`) futtatás előtt `public/`-ra kell igazítani. |
| `data/`, `raw/` | Nyers bemenetek (pontlista, országhatár, domborzat, irányítószámok, lajstrom, FIS-szektorok). |
| `tests/` | Playwright-tesztek; helyi szerver: `cd public && python3 ../tests/srv3.py` (port 8791). |
| `aipcheck/` | AIRAC-összevető szkript és az ellenőrzések eredménye. |

## Generálási sorrend

Minden szkript a tároló gyökeréhez képest dolgozik (bárhonnan futtatható), és Python 3 + shapely/numpy/matplotlib kell hozzá.

| Szkript | Bemenet | Kimenet | Megjegyzés |
|---|---|---|---|
| `tools/gen_ap.py` | `public/airports.json, runways.json, ad_reg.json, ad_freq.json, app_data.json` | `public/repterek.json` (alap) | utána a következő kettő |
| `tools/fill_runways.py` | `public/airports.json, runways.json, ad_reg.json`, `tools/src/vfr_manual.json`, `data/oa_runways_subset.json` (OurAirports), opcionálisan `data/osm_runways.json` | `public/runways.json` (hiányzó pályageometria és -szélesség; becsült helyzet jelölve: r[10]=1) | a `gen_ap.py` előtt |
| `tools/gen_ap_charts.py` | `tools/src/vfr_manual.json` | `public/repterek.json` (chartok, pályaszélesség) | |
| `tools/gen_ap_ops.py` | `tools/src/ap_ops.py` | `public/repterek.json` (üzemadatok, TIZ, NVFR, Szeged VFR-érkezés) | |
| `tools/gen_freq3.py` | `public/app_data.json, ad_freq.json, repterek.json` | `public/frekvenciak.html` | |
| `tools/make_map2.py` | `tools/data/*.py`, `data/countries.geojson`, `data/terrain_hillshade.png` | `build/` (app_data.json, PDF-térkép, pont-CSV) | **A `public/app_data.json` kézi utófeldolgozást is tartalmaz (BFIS-szektorok, szövegek, pontmezők)** – a `build/app_data.json`-t csak összevetés (diff) után szabad átvinni. |
| `tools/data/hu_special.py` | `data/countries.geojson` | `build/hu_special.json` | összevetés után → `public/` |
| `tools/build_single.py` | `public/` | `build/FIC_terkep_egyfajlos.html` | offline egyfájlos változat |

Ellenőrzés (2026-12-04): a `gen_ap → gen_ap_charts → gen_ap_ops → gen_freq3` lánc bájtra ugyanazt a `repterek.json`-t és `frekvenciak.html`-t állítja elő, ami élesben van. A régi, már nem használt szkriptek a `tools/legacy/` mappában vannak.

### AIRAC-frissítés menete
1. `aipcheck/airac_check.js` a böngészőben (vagy a láblécben az automatikus figyelő) → mi változott.
2. Változás esetén: `tools/src/ap_ops.py` / `tools/data/*.py` javítása, a fenti szkriptek futtatása, `git diff` ellenőrzése.
3. `public/index.html`: `DSTAT.airac` és `DSTAT.chk`; `src/worker.js`: `AIRAC0` → új kiadás dátuma.
4. Tesztek, majd push a `main` ágra (automatikus telepítés).

## AIRAC-ellenőrzés (2026-12-04)

- A térkép 54 pontja koordinátára egyezik az AIRAC 2026-11-26 ENR 4.4.1-gyel.
- ENR 2.1, 2.2, 4.4.1, 5.1, 5.3–5.6, GEN 3.3: a 2026-06-11 és 2026-11-26 kiadás között nincs tartalmi változás.
- Következő magyar kiadás: AIRAC 2027-01-21 (2026-12-24-re nincs magyar kiadás). Részletek: `aipcheck/eredmeny_2026-12-04.md`.

## Tesztek

- `tests/ci/test_site.py` – automatikus tesztek (pytest + Playwright): főmenü, kereső menüparancs, rétegkereső és TIZ-réteg, pontdoboz-rögzítés, Szektor (2000 ft, felvillanás), útvonaltervező (ADEP/ADES, repülőtéri profil), aloldalak, sötét téma, mobil menü.
- GitHub Actions (`.github/workflows/ci.yml`) minden push után lefuttatja őket, plusz a Worker szintaxis- és wrangler-próbáját. Az eredmény a tároló „Actions” fülén látszik.
- Helyben:
```
pip install pytest playwright && python -m playwright install chromium
cd public && SRVDIR=. python3 ../tests/srv3.py &      # http://localhost:8791
cd .. && pytest -q tests/ci
```
- Élő oldal ellenőrzése: `BASE=https://bryellecollection.com/fic/ pytest -q tests/ci` (a TIZ/útvonal tesztek az élő adatokra is érvényesek).
- `tests/legacy/` – korábbi, egyszeri ellenőrző szkriptek (nem részei a csomagnak).

Megjegyzés: a Cloudflare Workers Builds a push után azonnal telepít, a GitHub-tesztek ezzel párhuzamosan futnak. Ezért push előtt a teszteket helyben is lefuttatjuk.

## Automatikus AIRAC-figyelés

A Worker `/api/airac` végpontja 12 óránként (látogatáskor, vagy Cron Triggerrel) megnézi a következő 4 AIRAC-dátumot a HungaroControl eAIP-ben,
és a legújabb publikált kiadást összeveti a térkép adatkiadásával (`AIRAC0` a Workerben = `DSTAT.airac` az index.html-ben).
Új adatkiadás telepítésekor mindkét értéket át kell írni, és a `DSTAT.chk` dátumot is.
