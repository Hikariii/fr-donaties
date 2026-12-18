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
