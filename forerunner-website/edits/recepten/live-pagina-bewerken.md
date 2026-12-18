# Een live pagina direct bewerken

Gebruik dit alleen als de strategie zegt: "direct in de live pagina", en
alleen voor de pagina's die daar staan. Een bezoeker ziet elke opgeslagen
tussenstap.

Alle commando's vanuit `forerunner-website/`, met `R="node browser/run.js"` en
`E=edits/stappen`.

## Stappen

1. **Before-kopie.** `SLUGS=<slug> $R $E/controle/audit.js` en
   `SLUGS=<slug> $R $E/controle/meta.js`. Bewaar beide in `.plan/`. Voor een
   tekstwijziging ook de HTML van `<main>` met curl.
2. **Openen.** `TITLE="<titel>" SLUG=<slug> $R $E/pagina/open-edit.js`.
   Kijk of de editor geen oud, niet opgeslagen werk heeft: was een vorige stap
   mislukt, kies dan Exit en "Exit" (weggooien) en begin opnieuw.
3. **Inventaris.** `SLUG=<slug> $R $E/inhoud/inv.js`.
4. **Eén wijziging per stap**, met teruglezen. Voor tekst `fill.js` met
   `ONLY=<blok-id>`, voor een woord linken `ops.js`.
5. **Opslaan.** `SLUG=<slug> HEAD="<exacte titel>" $R $E/opslaan/save-live.js`.
   Weigert bij een andere titel, een uitgeschakelde pagina, of iets anders dan
   de ene footer buiten `<main>`. Save staat bij x ≈ 23, Exit bij x ≈ 100;
   er is geen PUBLISH.
6. **Verlaten.** `$R $E/pagina/exit.js`.
7. **Publiek controleren.** Binnen enkele seconden live. Vergelijk `audit.js`
   en `meta.js` met de before-kopie; alleen wat je wilde wijzigen mag anders
   zijn. Kijk op 390 en 1280 (`sheets.sh <slug> "1280 390"`).
8. **Logboek.** Een regel in `edits/LOGBOEK.md`, en het wijzigingslog in
   `.plan/`.

## Let op

- Een ander kan tegelijk dezelfde pagina wijzigen. Een verschil in tekst of
  links die je niet zelf wijzigde, is niet van jou: niet terugdraaien.
- Na het opslaan van een post krijgt de og:image-URL een nieuw tijdstempel.
  Vergelijk met de cijfers gemaskeerd.
