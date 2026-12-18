# Google Search Console

Search Console is de enige bron voor zoekopdrachten, posities, indexering en
de status van de verhuizing van forerunner.info naar forerunner.nl. De
interface is Nederlands. Standaard alleen lezen (zie `../README.md`).

## Openen

- Venster: `node browser/run.js <stap.js> --window gsc`.
- De eigenaar logt zelf in bij Google in dat venster. Het profiel onthoudt de
  sessie. Controleer aan het begin van een stap of je ingelogd bent; zo niet,
  stop en vraag de eigenaar.
- Start op `https://search.google.com/search-console` en kies de property
  linksboven in de property-kiezer. Een directe link naar een property werkt met
  de parameter `resource_id` (bijvoorbeeld `sc-domain%3Aforerunner.nl`); dat
  patroon is standaard Google, maar niet in onze bronnen bevestigd.

## Properties

| Property | Type | Opmerking |
| --- | --- | --- |
| `sc-domain:forerunner.nl` | domein | Toegevoegd 2026-11-20. Hier staan sitemap, indexering, URL-inspectie. |
| `https://forerunner.info/` | URL-prefix | Toegevoegd 2026-06-03, geverifieerd met een HTML-bestand. Hier staat de Wijziging van adres en de oude zoekdata. |

Het domein `sc-domain:forerunner.info` was niet toegankelijk voor het account
in de browser, terwijl een andere notitie (Bing) zegt dat het bestaat. Open de
property-kiezer en kijk wat er nu echt staat voordat je ervan uitgaat.

Sitemap: `https://www.forerunner.nl/sitemap.xml` (één sitemap).

## Wat we lezen en hoe

**Sitemaps** (property `.nl`). Let op laatste leesdatum, status en het aantal
ontdekte pagina's, en vergelijk dat met het aantal URL's in de live sitemap.
Squarespace bouwt de sitemap zelf; je kunt hem niet met de hand bewerken.

**Pagina's (indexering).** Toont "Geïndexeerd" tegenover "Niet geïndexeerd" met
redenen. Noteer de datum van "laatst bijgewerkt": die loopt dagen achter. Per
reden open je de regel om voorbeeld-URL's te zien (een beperkt aantal rijen). De redenen die we zagen: ontdekt maar niet geïndexeerd, geblokkeerd
door robots.txt, pagina met redirect, alternatieve pagina met canonical,
Google koos andere canonical, noindex, gecrawld maar niet geïndexeerd, 404.
Veel daarvan zijn bedoeld (oude `.info`-URL's, Squarespace-zoek- en tag-URL's,
redirects). Kijk per reden of het bedoeld is.

**URL-inspectie.** Gebruik het zoekvak bovenaan. Een inspectie-URL met `&id=` geeft
een 404, dus plak de URL in het zoekvak. Je ziet de geïndexeerde versie, niet de
live pagina: een inspectie bewijst dus niet dat een fix al is opgepakt. Noteer
per URL: op Google ja/nee, laatste crawl, door gebruiker aangegeven canonical,
door Google gekozen canonical, gecrawld als (smartphone), verwijzende pagina,
sitemap. Er is een dagelijks quotum; na 34 inspecties bleven er 17 URL's onbekeken. Het veld "Sitemaps" kan "tijdelijke verwerkingsfout" tonen; dat is
een weergavefout en geen indexeringsprobleem.

**Indexering aanvragen.** Alleen met goedkeuring van de eigenaar, voor een
benoemde lijst URL's (de eigenaar keurde er op 2026-12-14 vijf goed). Open de URL in het zoekvak,
klik "Indexering aanvragen" en wacht op de melding "Indexering aangevraagd.
URL is toegevoegd aan een prioriteitscrawlwachtrij". Een script dat naar de
dialoog zoekt kan hem missen; kijk dan op een schermafbeelding en noteer dat
het exacte tijdstip onbekend is. Nogmaals indienen verandert de positie in de
wachtrij niet. Vraag alleen opnieuw als de pagina echt veranderd is na de
laatste crawl.

**Wijziging van adres.** Open de property `https://forerunner.info/`, dan
Instellingen, dan Wijziging van adres. Daar staat de status ("Deze site wordt
verplaatst", nieuwe site, startdatum). Op 2026-12-12 gestart voor
forerunner.info naar forerunner.nl; actief. Alleen de eigenaar start of annuleert dit.
Dropdowns in dit formulier klik je op coördinaten; de opties verschijnen pas bij de tweede klik.

**Handmatige acties, Beveiligingsproblemen.** Altijd even lezen; verwacht
"Geen problemen gedetecteerd". In november stond op `.nl` een melding
"Misleidende pagina's"; de eigenaar besloot hem te laten staan. Op 2026-12-14
stond er niets meer. Gebruik geen wachtwoord-override.

**Links.** Het menu "Meer" bij de vier tabellen heeft "Csv downloaden". Voor
`.nl` was de lijst leeg (totaal 0); de externe links stonden nog bij `.info`.

**Core Web Vitals en HTTPS.** Geen veldgegevens ("onvoldoende gebruiksgegevens in
de afgelopen 90 dagen"); de rapportknop is dan uitgeschakeld. Het HTTPS-rapport
zonder problemen.

**Crawlstatistieken** (Instellingen). Zes CSV-bestanden per property. Handig om te zien
of Google al op het nieuwe domein crawlt en welk deel 301, 302 en 404 is.

## Exporteren

- **Prestaties:** "Exporteren" geeft CSV met Nederlandse kopteksten (Zoekopdrachten, Pagina's,
  Landen, Apparaten, Datums). De CTR is tekst met `%`. De bestandsnaam
  `Pagina's.csv` bevat een apostrof; hernoem naar `Paginas.csv`.
- Het filter zegt "16 maanden", maar de data begint op de dag dat Search
  Console voor de property is aangezet (voor `.info`: 2026-06-02). Er is dus
  geen vergelijking met vorig jaar.
- De som over pagina's klopt niet met de som per dag. Verklaring niet bevestigd.
- Veel klikken (74%) zitten in verborgen zeldzame zoekopdrachten. Zeg dat bij elke
  conclusie over zoekopdrachten.
- De Google-CSV-export kan met "downloadfout" mislukken. Dan lees je de tabel van het scherm en maak
  je zelf een CSV, en je noteert dat het een scrape is.
- Voor lijsten als "voorbeeld-URL's per indexeringsreden": sla de paginatekst en een schermafbeelding op
  per reden, in een map per datum.

Sla alles op onder `$FR_SEO_DATA/gsc/<datum>/<property>/` (zie `../README.md`).
De paginatekst van de instellingen bevat namen en e-mailadressen van
gebruikers: kopieer die niet naar rapporten.

## Vergelijken met een eerdere ronde

- Zelfde property, zelfde filter, zelfde periode (28 dagen, 3 maanden).
- Zet de gegevensdatum erbij. De Pagina's-rapportage loopt achter; vergelijk
  geïndexeerd/niet geïndexeerd en de redenen, niet losse dagen.
- Controleer of een URL die "niet geïndexeerd" was nu in de inspectie "Op Google" is.
- Voorbeeld van een uitkomst (2026-12-14): geïndexeerd 173, niet geïndexeerd 139 in
  8 redenen, sitemap 227 URL's ontdekt, status Gelukt.

## Valkuilen

- Een inspectie toont de geïndexeerde kopie, geen live test. Gebruik `controle.md` voor live.
- Verwacht geen zoekopdrachtcijfers voor `.nl` in de eerste weken; alles stond eerst op `.info`.
- Een verwijzing "geen verwijzende pagina gevonden" betekent: maak interne links (aanpassing via `../edits/`),
  vraag niet om indexering.
- Toon nooit persoonsgegevens uit de eigenaarslijst of gebruikersinstellingen in een rapport.
