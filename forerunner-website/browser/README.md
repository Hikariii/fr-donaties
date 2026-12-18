# browser: de gedeelde Playwright-basis

Alle delen (edits, SEO, go.forerunner.nl) gebruiken dezelfde browser en
dezelfde runner.

## De browser

`start.sh` start een Chrome for Testing met een DevTools-poort
(`127.0.0.1:9333`) en een eigen profiel in de werkmap. `caffeinate` houdt de
Mac wakker. Een vergrendeld scherm stopt de browser wel.

- De eigenaar logt in bij Squarespace, en waar nodig bij Google (Search
  Console), Bing en Ahrefs. Het profiel onthoudt dat.
- Draait de browser al, dan doet `start.sh` niets.
- Het oude profiel stond in `/tmp/fr-browser/profile`. Na de overstap naar de
  werkmap moet de eigenaar één keer opnieuw inloggen.

## Een stap draaien

```
node browser/run.js <stap.js>                    # eerste tabblad met "/config" in het adres (de beheeromgeving)
node browser/run.js <stap.js> --tab <tekst>      # eerste tabblad met <tekst> in het adres
node browser/run.js <stap.js> --window <label>   # eigen venster per label: sq, gsc, bing, ahrefs, ...
```

Een stap krijgt zijn invoer via omgevingsvariabelen, bijvoorbeeld
`TITLE="Myanmar" SLUG=myanmar node browser/run.js edits/stappen/pagina/open-edit.js`.

Een stapbestand is de **body** van een async functie. De runner geeft mee:

| Naam | Wat |
| --- | --- |
| `page` | de Playwright-pagina van het tabblad of venster |
| `ctx` | de browsercontext, voor `ctx.newPage()` |
| `fs` | `node:fs` |
| `require` | zoekt vanuit `browser/`, dus `require('./lib/headless.js')` |
| `L` | hulpfuncties voor de editor van Squarespace (`lib/editor.js`) |
| `cfg` | `config.js`: `cfg.out('shot.png')`, `cfg.admin`, `cfg.site`, `cfg.footerSectionId`, `cfg.userAgent` |
| `env` | `process.env` |

Wat de stap teruggeeft, komt op het scherm. Begint dat met `ABORT` of
`REFUSED`, dan heeft de stap niets gedaan en is de exitcode 3. Een fout geeft
`STEP ERROR` en exitcode 1.

## Regels voor een nieuwe stap

- Eén actie per stap, met een controle vooraf en een terugleescontrole
  achteraf.
- Kopregel in het Engels: wat de stap doet, welke `env` hij leest, en of hij
  iets wijzigt.
- Zoek elementen op label of tekst, niet op vaste coördinaten. Moet het toch met
  coördinaten, meet ze dan eerst op (`getBoundingClientRect`) en maak de foto
  met `scale:'css'`, zodat de pixels van de foto gelijk zijn aan de
  klikcoördinaten.
- Roep geen `setViewportSize` aan in het venster van de beheeromgeving. Latere
  stappen zien anders een ander formaat. Gebruik voor andere breedtes een nieuw
  tabblad met `Emulation.setDeviceMetricsOverride` (zie
  `edits/stappen/controle/gaps.js`).
- Een stap die langer duurt dan ongeveer twee minuten, gaat naar de
  achtergrond. Wacht dan op de melding en start hem niet nog een keer.
- Een publieke controle zonder login gebruikt `lib/headless.js`.

## Bestanden

| Bestand | Wat |
| --- | --- |
| `start.sh` | start de browser |
| `run.js` | draait een stap |
| `config.js` | beheeradres, site, poort, footer-id, werkmap; elk is te overschrijven met `FR_*` |
| `lib/editor.js` | hulpfuncties voor de Fluid Engine-editor (`L`) |
| `lib/headless.js` | headless browser voor publieke controles |
| `lib/chrome.js` | vindt de Chrome-bestanden van Playwright |
| `package.json` | `playwright-core` 1.66.0, vast |
