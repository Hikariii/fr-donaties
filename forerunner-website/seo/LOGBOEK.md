# Logboek SEO

Eén regel per werkblok. Alleen lessen over de **methode** (wat werkte, wat
faalde, wat je de volgende keer anders doet). Geen bevindingen over de site en
geen cijfers van een ronde: die horen in het rapport van die ronde in `.plan/`.

Formaat: `datum | onderdeel | les`. Nieuwste onderaan. Voeg een regel toe aan het einde van een
werkblok, ook als de les klein is.

## Beginregels (uit de rondes van november en december 2026)

- 2026-11-21 | scan | De crawler haalt ruwe HTML op zonder JavaScript, met 2 seconden tussen verzoeken, en slaat URL's met een querystring over. Wat van JavaScript afhangt is "moet gecontroleerd worden", geen bevinding.
- 2026-11-22 | fixes | Een item (bericht of project) zonder uitgelichte afbeelding verliest bij bewaren zijn deelafbeelding (og:image). Ontdekt door twee crawls te vergelijken. Controleer og:image voor en na elke bewaring en herstel via het tabblad Social Image van het item.
- 2026-11-22 | fixes | "Vervangen" op een afbeeldingsblok laat de alt-tekst vallen en zet het focuspunt terug op het midden. Lees `data-image-focal-point` live voor je vervangt en vul alt en focuspunt daarna opnieuw in.
- 2026-11-24 | bing | Squarespace schrijft vaak twee alt-attributen op één `<img>` (eerst de tekst, dan leeg). Lees het eerste. Een scan met `dict(attrs)` meldt dan te veel lege alt-teksten.
- 2026-11-24 | bing | Een Bing Site Scan van vóór een fix bewijst niets over die fix, en het totaal stijgt als er meer pagina's gescand worden. Plan een nieuwe scan een paar dagen ná de fix en vergelijk per soort melding.
- 2026-12-13 | bing | Site Move bestaat niet meer; "No pages found" op een onbekende URL betekent niet dat een tool leeg is. Vertrouw op 301's.
- 2026-12-13 | bing | Site Explorer-download exporteert alleen de gekozen map en heeft geen statuskolom; loop de boom af per map en per filter. Plak URL-lijsten (tot 100 per dag) in het tekstvak van "Submit URLs"; dubbelen tellen niet mee.
- 2026-12-13 | edits | Een H2 naar H1 omzetten: voeg eerst een CSS-regel per blok-id toe die de oude grootte behoudt. Controleer daarna `h1,h2,h3` van de hele pagina; "View Layouts" verandert kopniveaus.
- 2026-12-13 | controle | Na het verwijderen van een pagina is de sitemap uren tot dagen achter. De URL zelf geeft direct 404. Beoordeel de sitemap pas na een dag.
- 2026-12-13 | edits | Alleen items verplaatsen of herordenen waar om gevraagd is. Een plan dat een ander item wisselde werd door de automodus terecht geblokkeerd.
- 2026-12-14 | gsc | URL-inspectie toont de geïndexeerde kopie. Gebruik hem niet als bewijs dat een fix live is; gebruik `controle.md`.
- 2026-12-14 | gsc | "Indexering aanvragen" alleen voor een door de eigenaar goedgekeurde lijst. De melding "Indexering aangevraagd" staat kort in beeld; bij twijfel een schermafbeelding nemen en het onbekende tijdstip noteren.
- 2026-12-14 | ahrefs | "Export all issues" is uitgeschakeld op het gratis plan. Klap elke tabel open tot "Showing N of N", sla alles als JSON per crawl op en vergelijk twee crawls op meldingsnaam.
- 2026-12-16 | controle | Na ongeveer 100 snelle verzoeken geeft de live site een 429. Houd 1 verzoek per seconde aan en noteer een leeg resultaat na een 429 als "niet gecontroleerd".
