# SEO-velden en deelafbeelding

## Pagina

- SEO-titel en -beschrijving:
  `TITLE="<navigatietitel>" SLUG=<slug> STITLE="<titel>" SDESC="<beschrijving>" node browser/run.js edits/stappen/pagina/page-seo.js`.
  Squarespace zet " — Forerunner" achter de SEO-titel: laat de sitenaam weg.
- Deelafbeelding: `TITLE=.. SLUG=.. IMG=<pad naar jpg> ... pagina/page-social.js`.
  Zonder `IMG` kijkt de stap alleen.
- Alles lezen zonder te wijzigen: `pagina/page-look.js`.
- Controleren: `SLUGS=<slug> ... controle/meta.js` (titel, lengte van de
  beschrijving, og:title, og:image).
- Geen naam van een medewerker in een titel of beschrijving.

## Post of projectitem

1. Open het item (`pagina/open-path.js`, `SQ_PATH=/posts/...`), klik `Edit`.
2. Klik op `Post · Published` in de bovenbalk (`page.getByText('Post · Published')`).
   Een klik op een vast punt mist als de titel in het midden staat. Dat opent
   **Blog Post Settings** met tabs Content, Options, SEO, Social Image, Share,
   Location.
3. SEO: `textarea[aria-label^="SEO Title"]` en
   `textarea[aria-label^="SEO Description"]` (maximaal 400). Elk veld heeft een
   verborgen schaduw-textarea: kies op aria-label. Klik, `Meta+A`,
   `keyboard.insertText`. Sluiten slaat op; de Save-knop blijft grijs.
4. Social Image: `Add an Image` > `Select from library` > zoek + Enter > klik
   de tegel (controleer "1 SELECTED") > `ADD` > de `SAVE` van het paneel >
   `Close` > `Exit`. De `SAVE` van het paneel publiceert al.
5. Oude posts (2011-2013) hebben alleen miniaturen van 84-250 px: te klein voor
   og:image. Sla die over.
6. Een post opslaan zonder uitgelichte afbeelding kan de og:image kwijtraken.
   Controleer na het opslaan.

## Site-breed

Settings > Website > Social Sharing (`/config/settings/website/social-sharing`):
"social logo" is de og:image voor pagina's zonder eigen afbeelding. `Add a
social logo` accepteert `setFiles`; dan `SAVE`. Live binnen een minuut.
