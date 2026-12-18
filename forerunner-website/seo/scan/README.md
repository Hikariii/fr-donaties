# scan: crawlen en vergelijken van www.forerunner.nl

Python 3 (getest op 3.9), alleen de standaardbibliotheek. De scripts crawlen de
live site beleefd, halen de SEO-velden uit de ruwe HTML, vinden mechanische
problemen en vergelijken twee crawls. Ze veranderen niets op de site.

Alle commando's hieronder gaan uit van de hoofdmap van de repository. Noem
`TOOLS` = `forerunner-website/seo/scan`.

## Waar de uitvoer komt

De omgevingsvariabele `FR_SEO_DATA` is de map voor alle uitvoer. Standaard is
dat `.plan/seo-data` in de hoofdmap van de repo (het script loopt omhoog tot
de map die `forerunner-website` bevat). Daarin ontstaan:

- `crawl/<NAAM>/`: een crawl ("snapshot") met `raw/`, `fetched.jsonl` en de
  rapporten van de latere stappen;
- `fetch/`: losse opgehaalde pagina's van `fetch.py`;
- bij het samenvoegen van bevindingen: `findings/`, `coverage/`, `findings.jsonl`.

`.plan/` staat niet in git. Zet nooit crawls of exports in de repo.

```
export FR_SEO_DATA="$PWD/.plan/seo-data"   # optioneel; dit is de standaard
```

## Stap 1: crawlen

```
python3 TOOLS/fetch.py https://www.forerunner.nl/zending [--out MAP]
python3 TOOLS/crawl.py --snapshot 2026-12-20 [--max 1500] [--delay 2.0] [--resume]
```

`fetch.py` haalt één URL op, volgt redirects met de hand (maximaal 10 stappen),
bewaart de ruwe body en print JSON met elke stap, de headers, de grootte en de
sha256. `crawl.py` begint bij `/` en de sitemap, leest alleen `<a>` en `<area>`
uit de ruwe HTML, houdt zich aan `robots.txt` (groep `*`), haalt URL's op zonder
querystring (de querystring-vorm komt in `skipped.csv`) en doet voor bestanden
(`/s/`, PDF's, statische hosts) alleen een HEAD. Eén verzoek tegelijk, standaard
2 seconden pauze. Stopt met exitcode 3 bij een 429 of drie 5xx achter elkaar;
daarna hervat je met `--resume`. De sitemap wijst soms naar `forerunner.info`;
de crawler zet die om naar `www.forerunner.nl`.

Houd het bij de regel van één verzoek per seconde of rustiger.

## Stap 2: de crawl lezen

Draai in deze volgorde (veilig om opnieuw te draaien; ze schrijven elk alleen hun eigen bestanden):

```
python3 TOOLS/extract.py --snapshot NAAM [--jobs 4]   # pages.jsonl: alle velden per pagina
python3 TOOLS/census.py  --snapshot NAAM              # inventory.csv, census.md: klassen en indexeerbaarheid
python3 TOOLS/links.py   --snapshot NAAM              # links.csv, link-pages.csv, link-report.md
python3 TOOLS/detect.py  --snapshot NAAM              # detected.jsonl, detected-summary.md: mechanische problemen
python3 TOOLS/verify_extract.py --snapshot NAAM       # second-path.md: steekproef tegen pages.jsonl
```

Begrippen: `status` is wat de URL zelf antwoordde (eerste stap); `final_status` is
het einde van de redirectketen. `depth` in de crawl is niet de klikdiepte; die rekent
`links.py` zelf uit. Een link is `content` (in `<main>`), `footer` of `nav`.
De crawl bewaart geen responsheaders, dus `X-Robots-Tag` is niet te zien.

Bevragen zonder `pages.jsonl` volledig te lezen:

```
python3 TOOLS/view.py --snapshot NAAM --classes
python3 TOOLS/view.py --snapshot NAAM --where "h1_count == 0" --where "meta_description empty" --format md
python3 TOOLS/view.py --snapshot NAAM --count-by class
python3 TOOLS/view.py --snapshot NAAM --sort=-inlinks --fields url,inlinks,click_depth --limit 10
python3 TOOLS/view.py --snapshot NAAM --url https://www.forerunner.nl/anbi
python3 TOOLS/view.py --list-fields --snapshot NAAM
```

## Stap 3: twee crawls vergelijken (de fixcontrole)

Draai stap 2 voor beide crawls en dan:

```
python3 TOOLS/diff.py --old OUD --new NIEUW [--expected FILE] [--probe FILE] [--strict]
# uitvoer: $FR_SEO_DATA/crawl/NIEUW/diff-OUD/{diff.md,diff.json,expected.md}
```

Lees `diff.md` van boven: eerst "Possible regressions", dan de details (status,
redirects, velden, tekst, links, sitemap, mechanische problemen). Met `--expected`
controleer je een lijst verwachte wijzigingen, één regel per controle:

- `status PAD CODE`
- `redirect PAD -> DOEL CODE`
- `no-link DOEL [on PAGINA] [except P1,P2]`
- `link PAGINA -> DOEL [xN]`
- `text PAGINA contains "..."` en `text PAGINA lacks "..."`

Lege regels en regels met `#` worden overgeslagen. Een URL die geen pagina
linkt (bijvoorbeeld een oude mapping-bron) zit niet in de crawl; haal hem apart op
met `fetch.py` en geef die uitvoer mee met `--probe`. Een crawl is niet
deterministisch: bekijk "alleen in oud/nieuw" voor je een pagina "verwijderd" noemt.

## Voor één pagina: page_snapshot.py

Voor de snelle check van enkele pagina's na een edit (zie `../controle.md`):

```
python3 TOOLS/page_snapshot.py URL [URL ...] --out voor.json
python3 TOOLS/page_snapshot.py --diff voor.json na.json
```

## Bevindingen samenvoegen en rapport (optioneel)

Deze scripts horen bij de brede scan van november 2026. Gebruik ze alleen als je
opnieuw met agents en een bevindingenbestand wilt werken.

```
python3 TOOLS/merge.py [--root MAP]     # controleert findings/*.jsonl, controleert citaten, clustert
python3 TOOLS/make_scan_briefs.py NAAM [CODE_MAP]   # schrijft briefs/<AGENT>.md; zie het begin van het script
python3 TOOLS/make_html_report.py       # bouwt een enkelvoudig HTML-rapport uit report-baseline.md
```

`make_scan_briefs.py` verwacht de invoerbestanden van die scan (`deep-scan-plan.md`,
`audiences.md`, `research/`, `data/`) in `FR_SEO_INPUT` (standaard `FR_SEO_DATA`) en
`context.md` in `FR_SEO_DATA`. Het pad naar de code van de donatietoepassing geef je als
tweede argument of in `FR_DONATE_CODE`.

## Zelftests

Alle tests draaien offline en laten `FR_SEO_DATA` met rust (behalve `diff_selftest.py`, die een echte
crawl leest). Elke test print `ALL OK` als alles klopt:

```
python3 -I TOOLS/crawl_selftest.py        # nep-site: robots, redirects, hervatten, 429
python3 -I TOOLS/toolsb_selftest.py       # extract, census, links, detect op een nep-crawl (tijdelijke map)
python3 -I TOOLS/merge_selftest.py        # merge.py op een tijdelijke map
python3 -I TOOLS/page_snapshot_selftest.py
python3 -I TOOLS/diff_selftest.py         # slaat zichzelf over als de crawl 2026-11-21-night ontbreekt
```

`diff_selftest.py` heeft de crawl `crawl/2026-11-21-night` in `FR_SEO_DATA` nodig als bron van
echte records. Zonder die crawl print hij `SKIP` en eindigt zonder fout.

## Bekende grenzen

- Alleen ruwe HTML; wat JavaScript toevoegt is niet te zien.
- Een crawl van ruim 900 URL's bij 2 seconden pauze duurt ongeveer een half uur of langer.
  Draai hem op de achtergrond en houd de uitvoer in de gaten.
- Na twee pagina's staan er al ongeveer 930 URL's in de wachtrij; de limiet van 1500 kan dus bereikt
  worden. De volgorde is breedte eerst.
- Een redirectbron-rij bevat de body van het doel; dat wordt in de vergelijking niet dubbel geteld.
- De datumregel in `diff.py` negeert regels die alleen in een datum verschillen, ook als dat echt
  een wijziging is.
