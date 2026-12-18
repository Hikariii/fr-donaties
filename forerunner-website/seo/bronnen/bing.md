# Bing Webmaster Tools

Bing is belangrijk omdat DuckDuckGo, Ecosia en Yahoo zijn index gebruiken, en
Copilot en ChatGPT-zoeken er deels op leunen. Bing indexeert een nieuwe site
langzaam, dus handmatig indienen helpt. Standaard alleen lezen; indienen en
scans starten alleen na goedkeuring van de eigenaar (zie `../README.md`).

## Openen

- Venster: `--window bing`. De eigenaar logt zelf in.
- Startpagina: `https://www.bing.com/webmasters/home?siteUrl=https://www.forerunner.nl/`.
- Schermafbeeldingen zijn 2x (CSS-pixels = beeldpixels gedeeld door 2). De
  pagina is breder dan het venster, dus knoppen rechts ("Submit URLs", "Start new
  scan") vallen deels buiten beeld. Zoek ze met `getByText`, niet met coördinaten.

## Sites in het account

- `https://www.forerunner.nl/`: sitemap `https://www.forerunner.nl/sitemap.xml`.
- `forerunner.info`: toegevoegd op 2026-12-13 via de import uit Search Console.
  Het toont eerst niets ("tot 48 uur"). Het antwoordt alleen met 301 naar
  `.nl`, dus Site Explorer blijft misschien leeg.
- Bing noemt de host `forerunner.nl` zonder `www` in Site Explorer.
- `go.forerunner.nl` verschijnt als eigen node (1 geïndexeerde URL).

## Een site toevoegen via Search Console-import

Alleen met goedkeuring. Site-kiezer linksboven, "Add a site", "Import",
"Continue", Google-accountkiezer, twee keer "Doorgaan" (Nederlandse
toestemmingsschermen; het tweede toont de scope: alleen-lezen Search
Console). Bing komt terug op `/webmasters?...code=...`. De eerste keer toonde
het de welkomstpagina en negeerde de import. Herhaal de stappen één keer (de
toestemming is er al); dan opent het paneel "Import from Google Search
Console" met een sitelijst, en "Import" voegt de site toe. Bijwerking: Bing
bewaart een koppeling met Search Console (Settings, Google search console
accounts); intrekken kan via de Google-accountbeveiliging.

## Site Move bestaat niet meer

Het nieuwe Bing Webmaster Tools heeft geen Site Move. Onbekende URL's onder
`/webmasters/<naam>` geven "No pages found"; dat betekent niet dat een tool
leeg is. Bing adviseert permanente 301's; die staan er (http, kale domein en
`.info` geven 301 naar `https://www.forerunner.nl/`).

## Zijbalk

De secties Configuration, Tools & Enhancements en Security & Privacy zijn
accordeons (`.accordionItemHeader`), standaard dicht en onder de vouw. Klik
niet alles met `aria-expanded=false` open: dat opent ook de apps- en
instellingenpanelen.

## Site Explorer (indexdekking)

- Kies de node `forerunner.nl` en dan het filter (`.ms-Dropdown`: All URLs,
  Indexed URLs, redirecting, NOINDEX, ...). De grafiek toont geïndexeerd,
  uitgesloten, fouten en bekende URL's.
- **Download** exporteert alleen de gekozen map, niet de submappen, en heeft geen
  statuskolom. Voor alle URL's:
  1. Klap de boom open (`.siteExplorerFoldersList button[aria-label=Expand]`).
  2. Klik per map op de rij `.siteExplorerFolder`.
  3. Klik "Download", wacht met `page.waitForEvent('download')` en `saveAs` in een
     nieuwe lege map.
  4. Mapnamen bevatten verborgen tekens; strip met `/[^\w.\-]/g`.
- De boom verschilt per filter ("Indexed" verbergt mappen zonder geïndexeerde
  URL's). Loop de boom dus opnieuw af na een filterwissel.
- De grafiek (62) was hoger dan de download "Indexed URLs" (45). Waarschijnlijk telt de
  grafiek ook ontdekte, nog niet gecrawlde URL's (HTTP-code 0, geen crawldatum). Dat is een afleiding.
- Vergelijk de download met de live sitemap (zie `controle.md`): welke
  sitemap-URL's kent Bing niet, welke zijn geïndexeerd, welke zijn
  doorverwezen of 404.
- Uitgesloten URL's krijgen geen reden per URL in de interface. De filters voor
  robots.txt en NOINDEX tonen geen mappen als er niets is. Leid de reden af uit de
  HTTP-code in de export.

## URL Submission (indienen)

- "Submit URLs" opent een zijpaneel met een tekstvak, één URL per regel;
  `textarea.fill(lijst)` werkt voor 95 regels. Het paneel toont "Quota left for
  today": 100 per dag. Dubbele regels tellen niet mee (100 geplakt, 97 uniek).
- De lijst "Submitted" is gepagineerd (25 rijen). "Download all" geeft de
  volledige lijst.
- Werkwijze die goed werkte: bouw de lijst uit de actuele sitemap, haal de al
  geïndexeerde URL's eruit (Site Explorer-download) en de eerder ingediende,
  en controleer met curl dat elke URL 200 geeft. Volgorde: eerst gewijzigde
  pagina's, dan hoofd- en projectpagina's, dan berichten (nieuwste eerst), categorie- en
  tagpagina's als laatste. Sla de lijst op in de datamap.
- Er is geen IndexNow-integratie in Squarespace. De aanbeveling "High: IndexNow" kun je negeren;
  handmatig indienen vervangt het voor een kleine site.

## Site Scan

- "Start new scan". Velden: naam, bereik (Website/Sitemap/URL list), URL
  (voorinvuld), "Limit scan to" (getal, verplicht, geen standaard; quotum 1000
  pagina's) en e-mailoptie. Er draait maar één scan tegelijk.
- Lees het resultaat in een latere sessie: Site Scan, open de scan. Per
  probleemsoort is er "Download all" (CSV met pagina's). Dat werkte voor de alt-lijst;
  de download voor "meer dan één H1" faalde, dus alleen de eerste 25 pagina's
  waren leesbaar.
- Typische meldingen en wat ermee gedaan is:
  - **H1 ontbreekt**: te fixen in de editor (zie `../edits/`).
  - **Alt ontbreekt**: veel is platform (lijstminiaturen, auteursavatar,
    sectieachtergronden). Zie `controle.md` over het dubbele alt-attribuut.
  - **Meer dan één H1**: Squarespace toont op lijstpagina's elke titel als H1. Niet te fixen.
  - **HTML te groot**: platformuitvoer. Niet te fixen.
  - **Geblokkeerd door robots.txt**: Squarespace-standaardregels voor querystrings
    (`?tag=`, `?author=`, `?offset=`). Niets te doen.
- Een scan zegt niet wanneer hij pagina's heeft gecrawld. Draai hem een paar
  dagen na een fix, anders bevestigt hij de fix niet.

## Overige schermen

- **Search Performance**: begint op de dag dat de site is toegevoegd; weinig
  vertoningen. Noteer periode en cijfers.
- **AI Performance** (Copilot-citaties) en **Backlinks**: leeg of "No data available" voor een kleine site.
- **Recommendations**: lees mee; wat Squarespace niet kan, is platform.
- Niet zinvol voor ons: Microsoft Clarity (voegt een script en cookiekeuze toe, geen SEO).

## Vergelijken met een eerdere ronde

Zelfde tabel als vorige keer: geïndexeerd (grafiek), uitgesloten, fouten, bekende URL's,
aantal in de download "Indexed URLs", vertoningen en backlinks (6 maanden), en per
Site Scan het aantal pagina's, fouten en waarschuwingen per soort. Zet de
datum en het filter erbij. Een hoger totaal na een scan komt vaak doordat er
meer pagina's gescand zijn (limiet en gevonden URL's), niet doordat er meer fout is.
