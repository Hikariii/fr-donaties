# specs: voorbeelden van invoer

- `fill-voorbeeld.json` is de invoer voor `stappen/inhoud/fill.js` en
  `stappen/page.sh`: per blok-id de nieuwe HTML van dat tekstblok. De ids haal
  je met `stappen/inhoud/inv.js`. Een waarde die begint met een link en ` |`
  is een rij met links: `fill.js` begint dan op het scheidingsteken.
- `photos-voorbeeld.json` is de invoer voor `stappen/media/photos.js`
  (`PLACEMENT`): per slug een lijst met blok, bestand (relatief aan `BASE`) en
  alt-tekst. `=<naam>` als blok zoekt het blok op de bestandsnaam van de
  huidige foto. Dat is handig na een kopie, want dan zijn de blok-ids nieuw.

Zet echte specs van een opdracht in `.plan/`, niet hier. Maak ze bij voorkeur
met een script uit het brondocument, zodat de tekst letterlijk klopt.
