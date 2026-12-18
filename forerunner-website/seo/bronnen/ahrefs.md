# Ahrefs Webmaster Tools

We gebruiken het gratis plan (Webmaster Tools). Twee delen zijn nuttig: **Site
Audit** (technische crawl met meldingen) en **Site Explorer** (backlinks,
alleen voor geverifieerde domeinen). Standaard alleen lezen; een nieuwe crawl
starten doen we pas na goedkeuring van de eigenaar of als dat in de ronde is
afgesproken (zie `../README.md`).

## Openen

- Venster: `--window ahrefs`. De eigenaar logt zelf in op app.ahrefs.com.
- Project "Forerunner", id `10762026`. Site Audit staat op
  `https://app.ahrefs.com/site-audit/10762026`. De tabellen openen als "data explorer" met
  een `filterId` en een `issueId` in de URL; sla die URL per melding op zodat je dezelfde tabel
  de volgende ronde direct opent.
- Site Explorer werkt alleen voor geverifieerde domeinen. `forerunner.nl` werkt.
  `forerunner.info` gaf "Domain not verified". Verifiëren (DNS of koppeling met
  Search Console) zou de backlinks naar het oude domein tonen; dat is een
  beslissing van de eigenaar.

## Site Audit lezen

Wat we deden en wat werkte:

1. Open de laatste crawl. Noteer datum en tijd van de crawl, de gezondheidsscore, het
   aantal fouten, waarschuwingen en notities, en het aantal actieve meldingen.
2. Ahrefs vergelijkt met de vorige crawl. Noteer welke crawl dat is.
3. "Export all issues" is uitgeschakeld op dit plan. Ga dus per melding door de
   tabel en klap hem helemaal open tot er staat "Showing N of N". Lees de rijen uit
   de pagina (kolommen als URL, HTTP-status, "Is indexable"). Een eerste rij is vaak
   leeg; sla hem over.
4. Sla alle meldingen op als één JSON-bestand per crawl: een lijst met per melding `grp`, `sub`,
   `name`, `count`, `url` (de data-explorer-link), `show` ("Showing N of N") en `rows`
   (de tabelrijen). Meldingen die Ahrefs niet meer toont, hebben geen rij: het
   aantal is dan 0. Zo is een vergelijking tussen twee crawls een eenvoudige
   dict-vergelijking op `name`.
5. Zet elke melding in één van drie groepen:
   - **Fix**: wij kunnen het oplossen.
   - **Platform**: Squarespace-gedrag, niets aan te doen.
   - **Eigenaar beslist**: bijvoorbeeld wezen-pagina's die je moet koppelen of verbergen.

Platformmeldingen die we steeds tegenkomen (niet fixen):

- Pagina's linken naar menumappen (`/over-ons`, `/wat-wij-doen-1`, `/doe-mee`) die met 302 doorsturen.
- `/s/*.pdf`-links sturen met 302 door naar de Squarespace-opslag.
- http naar https en http-hop bij URL-mappings (Squarespace zet eerst `http://www`).
- Noindex op `/cart` en de donatiepagina's op `go.forerunner.nl` (bewust).
- Meerdere H1 op index-, categorie- en tagpagina's (elke titel is een H1).
- Lege categoriepagina's zonder H1; Squarespace toont dan een lege `<main>`.
- Categorie- en tagpagina's zonder meta description (er is geen veld).
- `/home` in de sitemap als niet-canonieke kopie van `/`, en `/` zelf niet.
- Artikelschema en datumvelden op gewone pagina's; "IndexNow" (geen integratie).
- Trage pagina's en trage respons voor AI-crawlers: koude cache bij Squarespace, wisselt per crawl.
- "Open Graph incompleet": opgelost met een afbeelding voor de hele site plus een beschrijving per bericht.

Controleer een melding altijd live voordat je haar "gefixt" noemt (zie
`controle.md`). Een crawl loopt dagen achter op wat je net hebt aangepast.

## Nieuwe crawl

- Start een nieuwe crawl vanuit Site Audit nadat een reeks fixes live staat. Dat
  is gratis. De crawl van 2026-12-14 duurde 12 minuten (332 URL's, 284 geteld).
- Wacht tot hij klaar is, lees hem opnieuw volgens de stappen hierboven en vergelijk met
  het vorige JSON-bestand. Verwacht dat sommige meldingen verdwijnen zonder dat je iets deed
  (cache, tijdelijke trage respons) en dat "notities" stijgen als Ahrefs nieuwe
  informatielijsten toevoegt (bijvoorbeeld "Changed pages not submitted to IndexNow").
- Een melding "Meta description changed" na een ronde meta-fixes is bewijs dat Ahrefs je
  eigen wijzigingen heeft gezien.

## Site Explorer lezen

Tabellen tonen op dit plan maximaal 50 rijen. Wat we noteerden:

- Overzicht (subdomeinen meegeteld): DR, aantal backlinks, verwijzende domeinen
  (gevolgd en niet-gevolgd), organische zoekwoorden, top-pagina's, AI-zichtbaarheid, gecrawlde pagina's
  per statuscode. Voor deze site is organisch 0: Search Console blijft de enige bron voor posities.
- Verwijzende domeinen: de meeste van de top 50 stonden als SPAM. Actie: geen,
  geen disavow, tenzij Search Console een handmatige actie meldt. Controleer elk kwartaal of dat zo blijft.
- Echte links: let op die naar `forerunner.info` wijzen. De 301 geeft de waarde door;
  vraag de eigenaar om de partij te laten wijzigen (voorkeur, niet urgent).
- Pagina's met inkomende links die op 404 of een http-doel eindigen.
- "Best by links", "Broken backlinks" en "Internal link opportunities" in Site Audit.
- Op het gratis plan vergrendeld of leeg: GSC Insights, Rank Tracker, de
  Opportunities-rapporten (er zijn geen zoekwoorddata), Web Analytics en Bot Analytics
  (vereisen een script of logtoegang).

## Wat je opslaat

Onder `$FR_SEO_DATA/ahrefs/`: `site-audit-<datum>.json`, `site-explorer-<datum>.json`, en een
rapport `ahrefs-<datum>.md` met een tabel "voor en na" voor de hoofdmeldingen.

## Valkuilen

- De crawl voor een fix laat de fix nog niet zien; vergelijk datums.
- De oude PDF-export van de eigenaar had alleen aantallen, geen URL's. Gebruik hem
  alleen als startpunt.
- Het aantal "geteld" in een crawl (billed pages) kan lager zijn dan de gecrawlde URL's.
- Platform of niet? Zoek eerst of Squarespace-uitvoer het veroorzaakt voordat je een fix
  voorstelt; veel meldingen op lijst-, categorie- en tagpagina's kun je niet repareren.
