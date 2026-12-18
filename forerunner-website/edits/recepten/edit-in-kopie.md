# Een bestaande pagina bewerken in een ongepubliceerde kopie

Gebruik dit als de strategie zegt: "werken in een kopie". De live pagina blijft
ongewijzigd tot de eigenaar de kopie live zet.

Alle commando's vanuit `forerunner-website/`, met `R="node browser/run.js"` en
`E=edits/stappen`.

## Stappen

1. **Vooraf.** Noteer de status van de live pagina: `$E/status.sh <slug>`
   (200). Bewaar een before-kopie: `SLUGS=<slug> $R $E/controle/audit.js`
   (kopieer `audit.json` naar `.plan/`).
2. **Kopiëren en meteen uitschakelen.**
   `SRC_TITLE="<titel>" SRC_SLUG=<slug> $R $E/pagina/page-copy.js`.
   De stap drukt Enter in het naamveld, opent de instellingen van
   "<titel> (Copy)", controleert dat de slug `<slug>-...` is, zet Enable Page uit
   en slaat op. De kopie is ongeveer 5 seconden publiek.
3. **Controleren.** `$E/status.sh <slug>-1` moet 404 geven. Geeft het 200,
   draai dan meteen `page-disable.js` (env `TITLE`, `SLUG`) voor de kopie.
4. **Hernoemen.** `TITLE="<titel> (Copy)" SLUG=<slug>-1 NEW_TITLE="CONCEPT – <titel>" NEW_SLUG=concept-<slug> $R $E/pagina/page-settings-set.js`.
   Weigert als de pagina aan staat.
5. **Rijen controleren.** Na elke kopie kan het naamveld op een andere rij
   openen. Lijst alle rijen met dezelfde titel met `page-nth.js` (env `TITLE`,
   `N`) en herstel titels op slug.
6. **Bewerken.** Open met `open-edit.js` (env `TITLE="CONCEPT – <titel>"`,
   `SLUG=concept-<slug>`). Gekopieerde pagina's hebben nieuwe blok-ids: haal ze
   op met `inv.js`, of zet een spec om met `mapids.js`. Werk volgens de
   recepten voor tekst, secties en foto's.
7. **Opslaan.** `SLUG=concept-<slug> HEAD="CONCEPT" $R $E/opslaan/save-concept.js`.
8. **Controleren.** `$E/sheets.sh concept-<slug>`, `audit.js`, `gaps.js` op 390
   en 1280. Vergelijk met de before-kopie.
9. **Overdragen.** Meld de eigenaar de tijdelijke slug en wat er anders is. De
   eigenaar zet de kopie live, wisselt de slugs en schakelt het origineel uit.

## Let op

- Een kopie houdt de inhoud en waarschijnlijk de SEO-teksten en de
  deelafbeelding van de bron. Pas die aan of laat ze leeg voor de eigenaar.
- Linken in de tekst naar de definitieve slugs, niet naar `concept-...`.
- Faalt `page-copy.js` halverwege, controleer dan het publieke adres van de
  kopie: die kan live staan.
