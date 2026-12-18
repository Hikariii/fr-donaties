# Een iframe van go.forerunner.nl toevoegen of wijzigen

Een iframe-wijziging in een Code Block (titel, id, hoogte, het script voor de
hoogte) mag je opslaan zonder opnieuw te vragen (toestemming van 2026-11-24).
Een nieuwe pagina, of een iframe op een pagina waar er nog geen stond, valt
daar niet onder: daarvoor is een edit-strategie nodig (`../edits/README.md`).

## Voor je begint

1. Kies het blok uit de bron: `docs/donatieformulier-inbedden.md` of
   `docs/actiepaginas.md` in de Forerunner-repo. Pas alleen `src`, `id` en
   `title` aan.
2. Controleer dat de backend de actie kent: `https://go.forerunner.nl/actie/<naam>/`
   geeft 200. De backend staat een iframe alleen toe op `forerunner.nl` en
   `www.forerunner.nl`.
3. Before-kopie: `SLUGS=<slug> node browser/run.js go-forerunner/controle/iframes.js`
   en bewaar de uitvoer in `.plan/`.

## In Squarespace

1. Open de pagina (`edits/stappen/pagina/open-edit.js`).
2. Een sectie met alleen een Code Block heeft geen vrij vak. Zet niets onder het
   blok in dezelfde sectie. Moet er iets boven, maak dan een nieuwe sectie
   erboven.
3. Open het Code Block (werkbalk `Edit`) en vervang de inhoud. Lees het veld
   terug: de tekst moet gelijk zijn aan het blok uit de bron.
4. In de editor draaien scripts niet. De iframe houdt daar zijn starthoogte
   (900 px voor het donatieformulier, 600 px voor een actiepagina). Houd die laag;
   anders maakt de Fluid Engine het blok te hoog.
5. Opslaan met de bewaakte stap uit de strategie (`save-live.js` voor een live
   pagina).

## Na het opslaan

1. `SLUGS=<slug> node browser/run.js go-forerunner/controle/iframes.js`
   (standaard op 390 en 1280). Elke iframe moet `ok` zijn: de iframe is even
   hoog als het formulier erin. `CUT` betekent afgekapt.
2. Bij een actiepagina ook met `QUERY="?maandelijks"` en, waar het bestaat, de
   terugkeer na betaling (`?donatie=...`, `?fout=...`, zie `docs/actiepaginas.md`).
3. Kijk naar de schermafbeeldingen `iframes-<slug>-<breedte>.png` in de werkmap.
4. Een betaling test je niet live. Een actiepagina heeft een testmodus:
   `https://go.forerunner.nl/actie/<naam>/?test` verstuurt niets en toont wat
   ze naar de backend zou sturen. Een terugkeer bekijk je met
   `?test&donatie=betaald` of `?test&fout=email`.
5. Een regel in `edits/LOGBOEK.md` als je iets nieuws leerde.

## Bekende valkuilen

- De formulieren melden hun hoogte na het laden en na 0,5, 1,5, 3 en 6
  seconden. Een controle eerder dan 7 seconden na het laden kan een te lage
  iframe zien.
- Mollie mag niet in een iframe. Het algemene formulier opent de betaling in een
  nieuw tabblad, een actiepagina in het hele venster (`target="_top"`).
