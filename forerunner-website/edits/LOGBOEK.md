# Logboek edits

Eén regel per blok werk, alleen lessen over de werkwijze. Wat er op de site is
gewijzigd, staat in het wijzigingslog in `.plan/`. Past een les een regel in
`WERKWIJZE.md` of een recept aan, wijzig die dan ook.

| Wanneer | Wat | Les |
| --- | --- | --- |
| 2026-12-12 | Koppen, CSS, opmaak van /christelijk-goed-doel | Deselecteren alleen met Escape; een klik opende de globale footer. View Layouts wijzigt kopniveaus. |
| 2026-12-13 | Alt-teksten, links, deelafbeeldingen, SEO-beschrijvingen van posts | Alt staat in `IMAGE ALT TEXT`, niet in `ALTERNATE FILENAME`. Link via selectie + knop `Link` in de hoofdpagina. |
| 2026-12-16 | Kaarten uit losse blokken | Pijltjes werken alleen met focus op het blok; reken rasterrijen opnieuw uit voor elke sleep. |
| 2026-12-17 | Kopie van een uitgeschakelde pagina | De kopie is meteen uitgeschakeld; de slug is de oude plus `-1`. |
| 2026-12-17 | Kopie van een live pagina | Het kopieerscript handelde op de verkeerde pagina. Controleer de slug van de kopie voor je hernoemt of uitschakelt; bevestig met een publieke 404. |
| 2026-12-17 | Myanmar: vijf, later zeven pagina's | `page.sh` vult een pagina in ongeveer een minuut. Gekopieerde pagina's krijgen nieuwe blok-ids (`mapids.js`). |
| 2026-12-17 | Eindcontrole | `fill.js` vergeleek alleen tekst; een wijziging van alleen een link werd overgeslagen. Nu vergelijkt hij ook links. |
| 2026-12-18 | Live pagina bewerken | Geen PUBLISH op een live pagina; `exit.js` zoekt "Exit" op tekst. Na een mislukte stap kan er niet-opgeslagen werk in de editor staan. |
| 2026-12-18 | Overzetting naar `forerunner-website/` | Paden algemeen gemaakt; `controle/ss.js` draait tegen de ingelogde browser. Andere stappen nog niet opnieuw gedraaid. |
| 2026-12-18 | Geefshop: nieuwe pagina `/geefshop` met iframe, in het hoofdmenu | Na de overzetting werken `page-copy`, `page-settings-set`, `page-seo`, `page-social`, `page-look`, `open-edit`, `inv`, `save-concept` en `exit`. Een kopie landt in "Not Linked"; `nav-move.js` zet haar in het menu. |
| 2026-12-18 | Sectie met één kop over de hele breedte | `delsec.js` faalt: de klik opent de tekst. Klik in de linkermarge (`secselect-margin.js`) en verwijder met `secremove.js`. |
| 2026-12-18 | Code Block vervangen | De editor is CodeMirror 6: een paste-event met `text/plain` werkt, teruglezen via `cmView.view.state.doc` (`codeblock-set.js`). |
| 2026-12-18 | Preview door de eigenaar | De editor en de beheer-URL tonen een iframe van go.forerunner.nl niet (frame-ancestors). Spreek in de strategie af hoe de eigenaar de iframe ziet. |
| 2026-12-18 | Testmodus via forerunner.nl | Het Code Block geeft alleen `donatie` en `fout` door, niet `test`. Test de flow door in een eigen headless pagina de iframe-src op `?test` te zetten (`geefshop-flow.js`). |
| 2026-12-18 | Kleine valkuilen | `page-nth.js` telt `N` vanaf 0. `esc.js` verlaat de beheeromgeving (tab staat daarna op de site). Lees het recept vóór je SEO zet: Squarespace zet zelf " — Forerunner" achter de titel. Een schermafbeelding van de hele pagina toont foto's met lazy loading pas na scrollen. `sheets.sh` gebruikte `python3 -I` en vond PIL niet. |
| 2026-12-18 | Zeven Myanmar-pagina's met één alinea per blok | Nieuwe stappen `inhoud/stack.js`, `inhoud/button-add.js`, `layout/refit.js` en `layout/mstack.js`. `editor.js`: `L.geom` rekent rijlijnen onder het raster door (slepen voorbij de onderkant), `L.selectSection` vindt ook een eerste sectie onder de vaste kop. |
| 2026-12-18 | Summary Block toevoegen | Palet: typ "Summary" in het zoekveld. Edit → Select a Page → vink Posts → Back → Filter Items → Tag. Design: lay-out Grid, "Number of Items" is een `input[type=range]`: focus en pijltjes, lees `value`. Paneel sluiten met Escape. |
| 2026-12-18 | Anker en SEO | Het nieuwe anker staat pas na herladen in `section.id`; het veld in het paneel klopt meteen. `page-seo.js`: het paneel heeft geen Save-knop meer en bewaart bij CLOSE. De stap klikt nu zelf CLOSE en leest titel en beschrijving terug van de pagina. |
| 2026-12-18 | Valkuil | Een sectie dupliceren kopieert ook het anker; zet meteen een nieuw anker. Een rand slepen in de telefoonweergave kan een foto ernaast platdrukken: controleer foto's na elke reeks. |
| 2026-12-18 | Nieuwe controles en Summary Block | `controle/textcompare.py` (tekst in twee richtingen) en `controle/live-diff.py` (live pagina's vóór/na). `inhoud/summary-add.js`: het paneel opent op de laatst gebruikte tab; Escape sluit het hele paneel; Back sluit soms eerst alleen de tag-lijst. |
