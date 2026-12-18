# Tekst, koppen en links

Zie ook [`../WERKWIJZE.md`](../WERKWIJZE.md), deel "Tekstblokken".

## Hele tekstblokken vervangen

1. `SLUG=<slug> node browser/run.js edits/stappen/inhoud/inv.js` voor de
   blok-ids.
2. Maak een spec: `{ "<blok-id>": "<h2>..</h2><p>..</p>" }`
   (voorbeeld: `edits/specs/fill-voorbeeld.json`).
3. `SPEC=<spec> SLUG=<slug> node browser/run.js edits/stappen/inhoud/fill.js`.
   Met `ONLY=<id>,<id>` alleen die blokken. Blokken die al kloppen, slaat de
   stap over. Elk blok wordt teruggelezen: `ok` of `DIFF`.
4. Opslaan met de bewaakte stap uit de strategie.

## Een stuk tekst vervangen of een woord linken

`OPS=<json> node browser/run.js edits/stappen/inhoud/ops.js` met een lijst:

```json
[
  { "blk": "<blok-id, optioneel>", "old": "oude zin", "new": "nieuwe zin" },
  { "word": "Grace Home", "link": "/projecten/grace-home" }
]
```

Hoe een link werkt in de editor:

1. Selecteer de tekst met een DOM-`Range` in het frame (`selectNodeContents`
   voor een bestaande link). Wacht ongeveer 1 seconde.
2. Klik op de knop `aria-label="Link"` in de **hoofdpagina** (niet in het
   frame).
3. Klik in het veld ("Enter link, search, or add files"), `Meta+A`, typ het
   pad.
4. Klik op de suggestie met precies dat pad. Dan Escape.

De popover van een link (`EDIT / COPY / REMOVE LINK`) werkt niet: `EDIT` sluit
zonder veld. Typen aan het eind van een link verlengt de link niet.

## Klassieke tekstblokken

Buiten Fluid Engine (oude secties, geïmporteerde posts):
`OLD="<exacte oude tekst>" HTML="<nieuwe html>" ... inhoud/classic.js`.

## Knoppen

`ID=<blok-id> TEXT="Doneer" URL_="https://go.forerunner.nl/donate/FR430" ... inhoud/btn.js`.

## Kopniveau wijzigen

1. Zet eerst een Custom CSS-regel per blok-id, zodat de grootte gelijk blijft.
2. Twee keer klikken in de kop, dropdown `Heading N ▾`, kies het niveau.
3. Opslaan. Controleer `h1,h2,h3` met `controle/audit.js`.

Eén H1 per pagina. Een nieuwe H1 is 63 px groot; pas de maat aan met een
CSS-regel per blok-id.

## Controleren

Vergelijk de `href`-lijst en de tekst van `<main>` voor en na
(`controle/audit.js`). Vergelijk tekst zonder spaties: een linkgrens voegt een
spatie toe als je tekstknopen met " " samenvoegt.
