# Secties en indeling, ook op de telefoon

Zie ook [`../WERKWIJZE.md`](../WERKWIJZE.md), delen "Secties" en
"Telefoonweergave". Stappen in `edits/stappen/layout/`.

## Sectie verwijderen (alleen op een eigen kopie)

`SECID=<sectie-id> MUST="<tekst die erin staat>" ... layout/delsec.js`, voor
een klassieke korte sectie `delsec2.js`. De stap weigert als de tekst er niet
in staat. Bevestig met `delconfirm.js` als de dialoog openblijft.

## Dupliceren, omhoog, omlaag

`SECID=<id> B=0 ... layout/secbtn.js` (0 dupliceren, 2 omhoog, 3 omlaag;
`TIMES=n`). Een kopie komt onder het origineel.

## Anker

1. `SECID=<id> ... layout/secset.js` (klassieke sectie: `secset2.js`).
2. `SECID=<id> A=<anker> ... layout/anchor.js`.
3. Opslaan, herladen, controleren met `S=<slug> ... controle/pub.js`.

## Sectie compact maken

- Fill Screen aan met Height S, of een layout uit View Layouts. Controleer na een
  layout altijd de kopniveaus.
- Hoogte in rijen: `SEC=<laatste 4 tekens> ROWS=<n> ... layout/secshrink.js`.

## Nieuwe sectie boven de eerste

Beweeg over de sectie, `ADD SECTION` aan de bovenrand, `Add Blank`, in de
lege sectie `ADD BLOCK` > `Text`. Een sectie met alleen een Code Block (de
donatieformulieren) heeft geen vrij vak: maak een nieuwe sectie erboven.

## Telefoon

1. Telefoonweergave: knop rechtsboven, de tweede van twee.
2. Volgorde: `WANT="<id> <id> ..." ... layout/order.js` voor één sectie.
3. Een blok verschuiven: `ID=<id> KEY=ArrowDown N=2 ... layout/nudge.js`.
   Begin bij het onderste blok.
4. Blokranden naar een rasterlijn: `OPS="<id>:s:<lijn> ..." ... layout/blockresize.js`.
5. Controleer gaten: `SLUGS=<slug> W=390 ... controle/gaps.js`.

De live Paraguay-pagina's hebben zelf lege vakken op de telefoon; die komen mee
met een kopie.

## Een blok verplaatsen op de desktop

Slepen. Pijltjes werken alleen als het blok zelf de focus heeft. Reken de
rasterrijen opnieuw uit voor elke sleep; de automatische rijen veranderen.
`L.setRect(id, r1, c1, r2, c2)` in `browser/lib/editor.js` sleept de randen
naar de juiste lijnen.
