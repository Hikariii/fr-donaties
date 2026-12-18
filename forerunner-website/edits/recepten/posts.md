# Blogposts en projecten

## Openen

`SQ_PATH=/posts/<slug> node browser/run.js edits/stappen/pagina/open-path.js`.
De instellingen van het item open je met een klik op `Post · Published` in de
bovenbalk (zie [`seo-velden-en-social.md`](seo-velden-en-social.md)).

## Depubliceren (Draft)

Instellingen > tab `Options` > rij `Status` > vink `Draft` aan > `SAVE` van het
paneel. De bovenbalk zegt dan "Post · Draft" en het adres geeft binnen enkele
seconden een 404. Dan `Exit`. Klik niet op `PUBLISH`.

Wil je het oude adres doorsturen, geef het item dan eerst een ander adres
(`<slug>-oud`), zet het op Draft en voeg de redirect toe
([`navigatie-en-redirects.md`](navigatie-en-redirects.md)).

## Verwijderen

Alleen als de eigenaar het vraagt. Instellingen > `Content` > scroll omlaag >
`DELETE` > `Delete`. Squarespace verwijdert het na 30 dagen definitief.

## Geïmporteerde posts (2011-2013)

- De tekst is één `website.components.html`-blok dat de editor als gewone
  tekst toont. Het model van de editor heeft **geen afbeeldingen**: afbeeldingen
  in `ssNonEditable` worden bij het laden weggelaten.
- Dode afbeeldingen weghalen: klik in de laatste alinea, typ `x`, Backspace,
  `Save`. De opgeslagen HTML heeft de afbeeldingen dan niet meer; de tekst blijft
  gelijk. Controleer met een diff van `<main>` zonder witruimte en zonder
  `<style>`.
- Heeft de post geen tekst (alleen een afbeelding): `x`, Save, Backspace, Save.
- Lange posts met één alinea: meet de laatste 12 tekens met een `Range`, scroll
  ze naar y=300, meet vier keer, en klik dan.
