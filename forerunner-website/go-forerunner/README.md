# go-forerunner: formulieren van go.forerunner.nl op forerunner.nl

De donatieformulieren draaien op go.forerunner.nl (de backend van Forerunner).
forerunner.nl toont ze in een iframe, in een Code Block van Squarespace. Dit
deel gaat over het inbouwen en controleren van die iframes. De code van de
formulieren zelf staat niet hier.

> **Let op:** deze formulieren ontvangen echte donaties. Een afgekapt of kapot
> formulier kost donaties.

## Waar de code staat

| Wat | Waar |
| --- | --- |
| Algemeen donatieformulier (`/donate`) en het Code Block ervoor | Forerunner-repo, `docs/donatieformulier-inbedden.md` |
| Actiepagina's (`/actie/<naam>/`) en hun Code Block | Forerunner-repo, `docs/actiepaginas.md`, code in `forerunner-info/templates/actie/` en `forerunner-info/static/actie/` |
| Lijst van acties met projecten en pagina op forerunner.nl | Forerunner-repo, `forerunner-info/models/Acties.php` |
| Bron van nieuwe actiepagina's (zoals de Geefshop) | deze repo, `docs/live/` (zie `docs/live/README.md`) |

Kopieer het Code Block altijd uit die documenten, niet uit een oude pagina. De
Playwright-test in de Forerunner-repo heeft een eigen kopie van het blok;
wijzig die twee samen.

## Welke pagina welk formulier heeft

Gecontroleerd op 2026-12-18 met `controle/iframes.js`:

| Pagina op forerunner.nl | iframe-id | Bron |
| --- | --- | --- |
| `/doneer` | `forerunner-donatieformulier` | `https://go.forerunner.nl/donate?embed=YES` |
| `/ondersteunen` | `forerunner-donatieformulier` | `https://go.forerunner.nl/donate?embed=YES` |
| `/geef-hoop-grace-home` | `grace-home-actie` | `https://go.forerunner.nl/actie/grace-home/` (FR230) |
| `/geef-hoop-paraguay` | `geef-hoop-paraguay` | `https://go.forerunner.nl/actie/geef-hoop-paraguay/` (FR430) |
| `/kind-sponsoren` | `kind-helpen` | `https://go.forerunner.nl/actie/kind-helpen/` (FR230 en FR430) |
| `/geefshop` | `geefshop` | `https://go.forerunner.nl/actie/geefshop/` (cadeaus met eigen projectcode, vrij bedrag op FR000); live sinds 2026-12-18, in het hoofdmenu na Nieuws |

Controleer de lijst opnieuw voordat je erop bouwt; een mens kan pagina's
wijzigen.

## Donatielinks op gewone pagina's

Een knop op een gewone pagina linkt naar een formulier met het project al
gekozen:

- `https://www.forerunner.nl/doneer?project=FR430` (op de site, met menu), of
- `https://go.forerunner.nl/donate/FR430` (los formulier).

`?project=FR430&bedrag=50` vult ook het bedrag in. Een onbekende of inactieve
code geeft de lijst van projecten met een melding. FR000 is "waar het het meest
nodig is".

## Lees verder

- [`iframe-bewerken.md`](iframe-bewerken.md): een Code Block met een iframe
  toevoegen of wijzigen.
- [`controle/iframes.js`](controle/iframes.js): publieke controle van alle
  iframes op een pagina, op 390 en 1280 pixels.
- [`controle/geefshop-live.js`](controle/geefshop-live.js) en
  [`controle/geefshop-flow.js`](controle/geefshop-flow.js): de Geefshop live,
  en de donatieflow in de testmodus. Draai ze met
  `node browser/run.js go-forerunner/controle/<naam>.js`.
