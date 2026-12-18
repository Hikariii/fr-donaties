# Afbeeldingen en alt-teksten

## Foto's vervangen met alt-tekst (bewezen 2026-12-17)

1. Maak een plaatsingsbestand (voorbeeld: `edits/specs/photos-voorbeeld.json`):
   per slug een lijst met `block`, `file` (relatief aan `BASE`) en `alt`.
   Na een kopie zijn de blok-ids nieuw: gebruik `=<oude-bestandsnaam>` als
   blok.
2. `PLACEMENT=<json> BASE=<map> SLUG=<slug> node browser/run.js edits/stappen/media/photos.js`.
   De stap stopt na ongeveer 95 seconden met "TIME, run again". Draai hem dan
   opnieuw; blokken die al goed zijn, slaat hij over.
3. Opslaan, daarna `controle/imgs.js` en `controle/audit.js` (alt per foto).

`Replace` op een afbeeldingsblok wist de alt-tekst en zet het brandpunt terug.
`photos.js` zet de alt daarom na elke vervanging opnieuw.

## Alleen de alt-tekst

- Afbeeldingsblok > werkbalk `Edit` > tab Content. `ALTERNATE FILENAME` wijzigt
  alleen de naam in de URL. De echte alt is het veld **`IMAGE ALT TEXT`**
  eronder (scroll in het paneel). `L.setAlt(blockId, alt)` doet dat.
- Klik op het blok linksonder (+25 px), niet in het midden: daar kan de
  sectiewerkbalk liggen en die selecteert de sectie.
- Typ, Tab, twee keer Escape voor het volgende blok. Het paneel toont de
  bestandsnaam: log die als bewijs van het goede blok.
- Het paneel slaat meteen op. De editor toont de nieuwe alt niet; de live pagina
  wel, binnen enkele seconden. Controleer met curl.
- Ongeveer 15 seconden per afbeelding.

## Waar geen alt-veld is

- Achtergrondafbeeldingen van een sectie (`section-background`), de kopfoto
  van de meeste pagina's.
- Dia's van de slideshow op de home.
- Uitgelichte afbeeldingen van posts (alleen `IMAGE EDITOR` en `REMOVE IMAGE`).
  Daardoor hebben de miniaturen op categorie- en tagpagina's geen alt.

Meld die, en ga ze niet najagen.

## Controleren

Een live `<img>` heeft twee alt-attributen: `alt="echte tekst" ... alt=""`.
Een browser gebruikt de eerste. Een parser die de laatste houdt (Python
`dict(attrs)`) meldt ten onrechte een lege alt. Gebruik "eerste wint".

## Een nieuw afbeeldingsblok

`ADD BLOCK` > `Image`. De `+` van het lege blok opent de bibliotheek of een menu
met `Select from library`. Zoek op bestandsnaam **en druk Enter**. Kies de
tegel met het vinkje linksboven en klik `ADD` (niet `DELETE` ernaast).
Uploaden van een bestand: `L.uploadImage(blockId, file)`.

Een afbeeldingsblok met Design > Fill gebruikt het brandpunt als
object-position. Een samenvattingsblok centreert het brandpunt. Hetzelfde getal
geeft dus een andere uitsnede.
