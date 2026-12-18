# edits: pagina's wijzigen en maken in Squarespace

Lees eerst [`../REGELS.md`](../REGELS.md).

## Eerst een edit-strategie, dan pas werken

Elke opdracht in Squarespace begint met een edit-strategie. Daarin staat hoe
je werkt, voordat je één klik doet.

1. Kopieer [`STRATEGIE-sjabloon.md`](STRATEGIE-sjabloon.md) naar
   `.plan/strategie-<opdracht>.md` en vul in wat je al weet.
2. Leg de open keuzes in **één vraagronde** voor aan de eigenaar. Stel alle
   vragen tegelijk.
3. De eigenaar keurt de strategie goed. Zet de datum van de goedkeuring in het
   bestand.
4. Werk daarna binnen de strategie, zonder tussendoor te vragen. De eigenaar
   controleert op het moment dat de strategie noemt.
5. Wil een stap iets wat niet in de strategie staat, bijvoorbeeld een andere
   pagina, een live edit terwijl de strategie een kopie noemt, of een foto die
   niet gecontroleerd is: stop en vraag. Werk de strategie bij na het
   antwoord.

Zonder goedgekeurde strategie wijzig je niets. Alleen lezen mag wel:
inventariseren, schermafbeeldingen, publieke controles.

### De keuzes in een strategie

- **Kopie of live.** Bij elke wijziging van een bestaande pagina is er een
  keuze:
  - In een **ongepubliceerde kopie** werken: kopiëren, de kopie meteen
    uitschakelen, controleren dat het adres een 404 geeft, daar bewerken. De
    eigenaar zet de kopie live. Recept:
    [`recepten/edit-in-kopie.md`](recepten/edit-in-kopie.md).
  - **Direct in de live pagina** werken: before-kopie, opslaan met de
    live-bewaking (`opslaan/save-live.js`), daarna publieke controle op 390 en
    1280 pixels. Recept:
    [`recepten/live-pagina-bewerken.md`](recepten/live-pagina-bewerken.md).
- **Foto's.** Worden foto's gecontroleerd, en door wie (eigenaar, agent, nog
  niet)? Mag een foto van herkenbare mensen naast een getuigenis staan?
- **Welke pagina's en slugs.** Met de definitieve slug en, bij een kopie, de
  tijdelijke slug.
- **Bron van de tekst.** Welk document, en of de tekst letterlijk moet.
- **SEO-velden en deelafbeelding.** Wel of niet in deze opdracht.
- **Controle door de eigenaar.** Aan het eind, of na de eerste pagina.

## Wat staat waar

| Bestand | Wat |
| --- | --- |
| [`STRATEGIE-sjabloon.md`](STRATEGIE-sjabloon.md) | het sjabloon voor de edit-strategie |
| [`WERKWIJZE.md`](WERKWIJZE.md) | hoe de editor werkt, wat faalde en wat werkt |
| [`recepten/`](recepten/) | stappenplannen per soort taak |
| [`stappen/`](stappen/README.md) | de scripts, per groep, met hun invoer |
| [`specs/`](specs/) | voorbeelden van invoer voor `fill.js` en `photos.js` |
| [`LOGBOEK.md`](LOGBOEK.md) | lessen per werkblok |

## Recepten

| Taak | Recept |
| --- | --- |
| Bestaande pagina bewerken in een kopie | [`edit-in-kopie.md`](recepten/edit-in-kopie.md) |
| Bestaande pagina live bewerken | [`live-pagina-bewerken.md`](recepten/live-pagina-bewerken.md) |
| Nieuwe pagina maken | [`nieuwe-pagina.md`](recepten/nieuwe-pagina.md) |
| Set pagina's voor een nieuw land of project | [`paginaset-nieuw-land.md`](recepten/paginaset-nieuw-land.md) |
| Tekst, koppen en links | [`tekst-en-links.md`](recepten/tekst-en-links.md) |
| Secties en indeling, ook op de telefoon | [`secties-en-indeling.md`](recepten/secties-en-indeling.md) |
| Afbeeldingen en alt-teksten | [`afbeeldingen-alt.md`](recepten/afbeeldingen-alt.md) |
| SEO-velden en deelafbeelding | [`seo-velden-en-social.md`](recepten/seo-velden-en-social.md) |
| Navigatie, pagina's uitschakelen, redirects | [`navigatie-en-redirects.md`](recepten/navigatie-en-redirects.md) |
| Blogposts en projecten | [`posts.md`](recepten/posts.md) |
