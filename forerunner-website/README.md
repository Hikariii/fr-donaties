# forerunner-website

Hoe we werken aan www.forerunner.nl: pagina's bewerken, nieuwe pagina's maken,
SEO meten en de formulieren van go.forerunner.nl inbouwen. De site draait op
Squarespace 7.1 (Fluid Engine). Een agent bewerkt de site met Playwright in een
browser waarin de eigenaar zelf inlogt.

De documenten zijn in het Nederlands. Code en commentaar in code zijn in het
Engels.

## Wat staat waar

| Map | Lees dit als je ... |
| --- | --- |
| [`REGELS.md`](REGELS.md) | ... iets op de site gaat doen. Altijd eerst. |
| [`browser/`](browser/README.md) | ... de browser moet starten of een stap wilt draaien. |
| [`edits/`](edits/README.md) | ... een pagina wilt wijzigen of maken in Squarespace. Begin met een edit-strategie. |
| [`seo/`](seo/README.md) | ... wilt meten met Search Console, Bing of Ahrefs, of een SEO-ronde doet. |
| [`go-forerunner/`](go-forerunner/README.md) | ... het donatieformulier of een actiepagina van go.forerunner.nl in een pagina zet of controleert. |

Later kunnen er mappen bij komen, bijvoorbeeld voor de lokale kloon van de
site (nu in `.plan/site/`).

## Starten in vier stappen

Draai alles vanuit de map `forerunner-website/`.

1. Eenmalig: `cd browser && npm install && npx playwright-core install chromium chromium-headless-shell`.
2. Start de browser: `browser/start.sh`. De browser luistert op poort 9333.
3. Vraag de eigenaar om in te loggen in dat venster. Typ nooit zelf in een
   inlogscherm.
4. Controleer met een stap die alleen leest:
   `node browser/run.js edits/stappen/controle/ss.js`. Die geeft het adres, het
   aantal open dialogen en het aantal pagina's in het paneel, en maakt
   `shot.png` in de werkmap.

De werkmap is `~/.cache/forerunner-website` (of `$FR_WORK_DIR`). Daar staan
het browserprofiel, schermafbeeldingen en tijdelijke bestanden. Een herstart
van de Mac wist die map niet, en de eigenaar blijft dus ingelogd.

## Waar het werk van een opdracht blijft

- In deze map: de werkwijze, regels, recepten, scripts en sjablonen. Die gaan
  via een pull request.
- In `.plan/` (niet in git): de ingevulde edit-strategie van een opdracht,
  metingen, exports, before-kopieën, schermafbeeldingen die je wilt bewaren en
  het lange wijzigingslog.

## Blijven leren

Na elk blok werk schrijf je in het logboek van het deel (`edits/LOGBOEK.md`,
`seo/LOGBOEK.md`) wat werkte of faalde. Klopt een regel in de werkwijze niet
meer, vervang hem dan. Zet geen tegenstrijdige regels onder elkaar.

## Herkomst

De kennis komt uit de sessies van november en december 2026 in de
Forerunner-repository. De oude bestanden staan in `Forerunner/.plan/`:
`landproject/playwright/WERKWIJZE.md`, `seo/browser/squarespace-editing-notes.md`,
`landproject/NEW-COUNTRY.md` en `seo/`. Lees ze alleen als iets hier
ontbreekt, en zet het dan hier.
