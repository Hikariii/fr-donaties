# Navigatie, pagina's uitschakelen, redirects

## Pagina uitschakelen

`TITLE="<titel>" SLUG=<slug> node browser/run.js edits/stappen/pagina/page-disable.js`.
De stap controleert de slug, zet de schakelaar "Enable Page" uit, leest terug en
slaat op. De kop zegt dan `Page · Disabled`. Het adres geeft binnen enkele
seconden een 404 (`status.sh <slug>`). De sitemap loopt achter.

## Pagina in de navigatie verplaatsen

- Een hoog venster toont het hele paneel, zodat je niet hoeft te scrollen.
  Gebruik daarvoor een eigen venster (`--window nav`), niet het venster van de
  editor.
- In een map zetten: `locator.dragTo(doel, {sourcePosition:{x:20,y:10}, targetPosition:{x:20,y:21}, steps:30})`
  op het laatste item van de map. De pagina landt **boven** dat item.
- Als laatste in de map: met de hand `mouse.move/down/move(steps:40)/up`, met
  de muis 4 px onder de onderrand van het laatste item, in **één** stap. Een
  stap die eindigt met de muis ingedrukt laat hem hangen.
- Slepen slaat meteen op.
- Een nieuwe pagina of kopie landt in "Not Linked". Op hoofdniveau zetten,
  na een bestaand item: `nav-look.js` en dan
  `T="<titel>" AFTER="<titel erboven>" node browser/run.js edits/stappen/pagina/nav-move.js --window nav`
  (bewezen voor Geefshop na Nieuws, 2026-12-18). Een uitgeschakelde pagina
  staat grijs in het menu en is publiek onzichtbaar.
- De oranje knop Doneer rechts is een knop in de header, geen pagina in de
  navigatie. "Tussen Nieuws en Doneer" is dus: als laatste in Main Navigation.
- Verplaats nooit items die niet in de opdracht staan.

## Redirects (URL mappings)

Settings > Developer Tools > URL Mappings
(`/config/settings/developer-tools/url-mappings`). Eén regel per redirect:
`/oud -> /nieuw 301`.

1. Bewaar de hele lijst voor de wijziging in `.plan/`
   (`url-mappings-before-<datum>.txt`).
2. Voeg de regel **aan het eind** toe. Wijzig geen andere regels.
3. Sla op en lees de lijst terug. Die moet gelijk zijn aan de oude lijst plus
   jouw regel.
4. Controleer live: een 301 in één stap naar een 200. Geen ketens: wijs een
   oude redirect naar het nieuwe doel in plaats van een stap toe te voegen.
5. Een redirect werkt niet zolang er een pagina op het oude adres staat (die
   geeft 200). Zet die pagina dan op Draft of geef haar een ander adres.
6. Gebruik altijd 301, niet 302.

Squarespace maakt van een relatief doel soms `http://www...` (een extra stap).
Dat is in de editor niet op te lossen.

## Footer

De footer is globaal: alleen als de opdracht precies dat vraagt.

- Een klik op een footeralinea op een pagina in Edit opent "Editing Site
  Footer / Global". Scroll de footer in beeld en meet vier keer (1,5 s na
  elkaar) voor je klikt.
- Tekst toevoegen: twee keer klikken in de alinea, `End`, typen. Linken zoals in
  [`tekst-en-links.md`](tekst-en-links.md).
- Opslaan met `Save` (38,27), dan `Exit` (100,27).
