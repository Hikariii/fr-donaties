# Werkwijze in de editor van Squarespace

Hoe de editor van forerunner.nl werkt, en wat faalde en wat werkt. De recepten
verwijzen hiernaar. Squarespace 7.1, Fluid Engine. Beheeradres:
`https://sjoerd-vannoort-cmlt.squarespace.com` (in `browser/config.js`).

## Opbouw van de editor

- Het paneel Pages staat op `/config/pages`. De inhoud van een pagina staat in
  een iframe; werkbalken, panelen en de mediabibliotheek staan in de hoofdpagina.
  `L.fr()` geeft het frame van de pagina.
- Open een pagina via haar rij in het paneel en klik op `Edit`
  (`pagina/open-edit.js`). Een post of een andere pagina open je via het pad
  (`pagina/open-path.js`, env `SQ_PATH`).
- Het label in de kop zegt waar je bent: `Page · Published`, `Page · Disabled`,
  `Post · Published`, of `Editing Site Footer – Global`. Kijk ernaar bij twijfel.
- Het venster van de beheeromgeving is 1426 x 696 pixels als je
  `start.sh` gebruikt. Roep geen `setViewportSize` aan.

## Paneel Pages (bewezen 2026-12-17)

- Rijen: `button[aria-label="Page settings <navigatietitel>"]`. Beweeg eerst
  over de rij en klik dan op dat tandwiel.
- **Grijze rij = uitgeschakelde pagina**, zwart = live. De berekende tekstkleur
  is voor beide gelijk; kijk naar de schermafbeelding.
- De instellingen tonen Page Title, Navigation Title, URL Slug, Enable Page en
  onderaan DUPLICATE PAGE / THIS PAGE IS DISABLED / DELETE PAGE. Sluit met
  `Close`. Tabs: General, SEO, Social Image, Advanced.
- Het paneel slaat op met zijn eigen `SAVE` (linksboven in het paneel). De
  `Save` van de editor blijft dan grijs.
- Na het sluiten van de instellingen kan het paneel Pages dicht zijn. Open het
  opnieuw met `pagina/pages-panel-open.js` als er geen rijen zijn.
- Terwijl een naam bewerkt wordt, heeft die rij geen knop "Page settings".
  Tellen van die knoppen zegt dan "niets toegevoegd". Kijk naar de
  schermafbeelding of naar het veld met focus.

## Klikken: wat faalde en wat werkt

| Faalde | Werkt |
| --- | --- |
| `locator.click()` op inhoud in het frame: een blok-overlay vangt de klik | `page.mouse.click(frame.x + x, frame.y + y)` met coördinaten uit `getBoundingClientRect()` of een tekst-`Range` in het frame |
| Een knop zoeken met `filter({visible:true})`: er zijn veel verborgen kopieën van werkbalken | De knop kiezen waarvan het midden `document.elementFromPoint(...) === knop` haalt |
| Een werkbalkknop kiezen op hoogte: raakte de werkbalk van een andere sectie | Eerst over de sectie bewegen, dan op label klikken |
| `hasText:'SAVE'`: de hoofdletters komen uit CSS | Zoeken op `innerText` zonder hoofdlettergevoeligheid, of `getByRole('button',{name:'Save',exact:true})` |
| Klikken om te deselecteren: kwam eens op de footer en opende de globale footer | Deselecteren met Escape, of klikken in de padding van de eigen sectie (`inhoud/blur.js`) |
| Coördinaten meten vóór `scrollIntoView` klaar was | Scrollen, ongeveer 800 ms wachten, meten, klikken. Op lange pagina's vier keer meten, 1,5 s na elkaar |
| Escape om een blokpaneel te sluiten | Klikken in de padding van de sectie (`inhoud/blur.js`) |
| Escape in het naamveld na een kopie: opent de volledige preview | Enter; `pagina/unpreview.js` gaat terug |
| `exit.js` klikte op een vast punt en miste | Zoeken op de tekst "Exit" |

Labels in panelen lijken in hoofdletters, maar de tekst is anders
("Replace"). Vergelijk zonder hoofdlettergevoeligheid.

## Tekstblokken

- Tekst bewerken: twee keer klikken op de tekst (eerste klik selecteert het
  blok, tweede zet de cursor). Is `document.activeElement.isContentEditable`
  onwaar, probeer dan een dubbelklik, of de knop `Write` in de blokwerkbalk
  (niet `Edit`, dat is het ontwerp).
- Hele inhoud vervangen: `L.replaceText(blockId, html)`. Die selecteert alles en
  plakt HTML met een `ClipboardEvent`. Dat werkt in een gefocuste ProseMirror.
- Stukken weghalen zonder opnieuw te typen: zet een DOM-`Range` over de delen en
  druk Backspace. ProseMirror volgt de DOM-selectie.
- Een tekstrij die uit links bestaat: klik op het scheidingsteken `|`, niet op
  de tekst. Een klik op een link start het bewerken niet. `fill.js` doet dat
  vanzelf als de nieuwe HTML met een link en ` |` begint.
- Tekstblokken krimpen bij kortere tekst; een foto ernaast houdt zijn maat.
  Kijk of er gaten onder ontstaan (`controle/gaps.js`).
- Een terugleescontrole moet vergelijken wat je wijzigt. `fill.js` vergelijkt
  tekst én linkadressen.
- Eén alinea per blok (bewezen 2026-12-18): bouw de kolom met
  `inhoud/stack.js`. Een nieuw blok landt op rij 1–3, kolom 2–10, en heeft de
  focus. Verplaats het eerst met de pijltjes; daarna pas randen slepen. Een
  sleep over een ander blok pakt anders dat blok. Pijltjes gaan verloren bij
  snel drukken: wacht 250 ms en lees terug.
- Rijen zijn ongeveer 39,5 px (28,47 + 11 tussenruimte). Aantal rijen voor een
  blok: `ceil((hoogte + 11) / 39,47)`. Daarna `layout/refit.js` als de kolom
  verschoven is.
- Rechterrand op kolomlijn 27 laat zich niet naar 26 slepen: schuif het blok
  eerst één kolom naar links, en zet dan de rand.
- Onderaan het raster stoppen de pijltjes. Sleep de onderrand van het blok
  een paar rijen omlaag; dan groeit het raster.
- Een leeg tekstblok zonder ProseMirror is niet te vullen. Verwijder het en maak
  een nieuw blok.

## Kopniveaus

- Dropdown `Heading 3 ▾` in de opmaakbalk, dan de optie `Heading 2`.
- Zet eerst een Custom CSS-regel per blok-id, zodat de grootte niet verspringt
  (LESS 1.3.3: schrijf `calc` als `~"calc(...)"`).
- **View Layouts** splitst kop en tekst in twee blokken en wijzigt het
  kopniveau (H2 wordt H3, één keer H1). Controleer `h1,h2,h3` per sectie na
  elke layout.

## Secties

- Beweeg over een sectie (muis aan de rechterrand, bovenkant + 120) voor de
  werkbalk: Open Section Settings, Duplicate Section, Move Section Up/Down,
  Remove Section, View Layouts.
- De n-de `button[aria-label="Open Section Settings"]` hoort bij sectie n. Voor
  een korte sectie (61 px) werkt hover niet; klik die knop dan via
  `page.evaluate`.
- "Klassieke" secties (buiten Fluid Engine, zonder `.fe-block`, zoals "Verhalen
  uit ...") selecteer je met een klik op x=20 (`layout/secset2.js`,
  `layout/delsec2.js`). Tekst daarin wijzigen: `inhoud/classic.js`.
- Een sectie dupliceren is de snelste manier om een lange tekst te splitsen. De
  kopie komt direct onder het origineel.
- Tab Colors: LIGHTEST 1 = '', LIGHT 1 = `light`, BRIGHT 2 = `bright` (roest),
  DARK 1 = `dark`. De footer is `dark-bold`: eindig een pagina niet met een
  donkere sectie.
- Fill Screen uit maakt de sectie precies zo hoog als de inhoud. Beter: Fill
  Screen aan met Height S, of een layout.
- Ankers: de naam staat onder in de sectie-instellingen ("Add name",
  `layout/anchor.js`). Nieuwe ankers zie je pas na opslaan en herladen; de
  editor toont tot dan het oude id. Controleer in een nieuw tabblad
  (`controle/pub.js`).

## Telefoonweergave

- Knop rechtsboven (de tweede van twee). Het paginaframe is dan 428 px breed.
- De volgorde op de telefoon kan anders zijn dan op de desktop. Kijk wat er
  direct onder een getuigenis staat.
- Volgorde van één sectie zetten: `layout/order.js` (env `WANT` = blok-ids in
  volgorde). Een blok omlaag schuiven met het toetsenbord:
  `layout/nudge.js`; begin bij het onderste blok.
- Een heel tekstblok selecteren op de telefoon: één klik op de rechterrand van
  het blok, in het lege deel, zodat de grepen verschijnen. Dan de pijltjes
  (`layout/keys.js`). Een klik op de tekst start het bewerken; dan verplaatsen
  de pijltjes alleen de cursor.
- Op de telefoon groeien tekstblokken zelf naar hun tekst. Zet je ze met
  randen op één rij, dan schuiven ze over elkaar. Gebruik `layout/mstack.js`:
  van boven naar onder, elk blok op de eerste vrije rij.
- `layout/secshrink.js` werkt ook in de telefoonweergave en haalt daar lege
  rijen onder het laatste blok weg.
- `layout/secshrink.js` sleept de onderrand van een sectie omhoog,
  `layout/blockresize.js` sleept een blokrand naar een rasterlijn.

## Opslaan en verlaten

- `Save` houdt de editor open. Sla op na elk afgerond blok werk.
- Een live pagina heeft geen PUBLISH-knop; Save en Exit staan verder naar links.
- Opslaan altijd met een bewaakte stap: `opslaan/save-concept.js` voor een
  uitgeschakelde pagina, `opslaan/save-live.js` voor een live pagina die in de
  strategie staat. Beide weigeren bij een verkeerde slug, een andere titel, of
  meer dan de ene footer-sectie buiten `<main>`.
- Faalt een stap, dan kan de editor nog open staan met werk dat niet is
  opgeslagen. De volgende stap werkt daar dan op verder. Kies Exit, dan "Exit"
  (weggooien) in "Exit Without Saving?", en lees het raster terug.
- Wijzigingen in een blokpaneel (alt-tekst) en in het instellingenpaneel worden
  meteen opgeslagen. De Save-knop blijft dan grijs.
- Sla op na elke afgeronde sectie, niet pas aan het eind van de pagina. Gaat
  daarna iets mis, dan verlies je alleen die ene sectie.
- Is een reeks stappen misgegaan (blokken over elkaar, foto platgedrukt), gooi
  het werk dan weg (Exit, dan `Exit` in "Exit Without Saving?") en begin
  opnieuw vanaf de laatste Save. Herstellen kost meer tijd en laat vaak resten
  achter.
- Een reeks die langer dan 10 minuten duurt (een lange `stack.js`), draai je
  op de achtergrond met de uitvoer naar een bestand. Een opdracht op de
  voorgrond wordt na 10 minuten afgebroken, en de stap stopt dan halverwege.

## Controleren

- Op de opgeslagen pagina, niet in de editor: `controle/audit.js` (koppen,
  links, afbeeldingen met alt, tekst, breedte-overloop, footer) en
  `controle/meta.js` (titel, beschrijving, og:image).
- Als beheerder kun je ook een uitgeschakelde pagina bekijken:
  `<beheeradres>/<slug>?noredirect`.
- Weergavebladen op 1280, 768 en 390: `stappen/sheets.sh "<slugs>"`. Kijk naar
  elk blad.
- Een schermafbeelding van een hele lange pagina mist foto's. Beoordeel foto's
  één voor één (`controle/imgs.js`).
- `controle/ss.js` maakt een schermafbeelding van het huidige venster zonder
  iets te wijzigen.
- Een relatieve link wordt in Squarespace soms `http://www...` (extra
  doorverwijzing). Dat is in de editor niet op te lossen.
