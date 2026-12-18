# Een nieuwe pagina maken

Een nieuwe pagina is nooit meteen publiek. Hoe een kopie start, hangt af van de
bron (bewezen 2026-12-17):

| Bron | Na het maken |
| --- | --- |
| Kopie van een **uitgeschakelde** pagina | meteen uitgeschakeld |
| Kopie van een **live** pagina | eerst aan: meteen uitschakelen (`page-copy.js` doet dat) |
| Blanco nieuwe pagina | eerst aan |

Kies daarom een uitgeschakelde pagina als bron als die er is. De eerste keer
kopieer je een live voorbeeld met `page-copy.js`; daarna kopieer je je eigen
uitgeschakelde pagina's.

## Stappen

1. Strategie: titel, definitieve slug, tijdelijke slug (`concept-<slug>`),
   sjabloonpagina en de bron van de tekst.
2. Kopieer zoals in [`edit-in-kopie.md`](edit-in-kopie.md), stappen 2 t/m 5.
   Na een kopie van een uitgeschakelde pagina: DUPLICATE PAGE, Confirm, Enter
   in het naamveld; de slug is dan de oude plus `-1`. Hernoem met
   `page-settings-set.js`.
3. Leeg de SEO-velden en de deelafbeelding van de bron, of zet de nieuwe
   (`page-seo.js`, `page-social.js`).
4. Inventariseer de blokken (`inv.js`) en tel de woorden per tekstblok in het
   sjabloon. Schrijf de tekst op die lengte; de layout blijft dan heel.
5. Vul alle teksten in één keer: `edits/stappen/page.sh "CONCEPT – <titel>" concept-<slug> <spec.json>`.
6. Pas aan wat anders moet: secties weg (`delsec.js`), knoppen (`btn.js`),
   ankers (`anchor.js`), foto's (`photos.js`).
7. Controleer telefoon en desktop, en of de pagina 404 geeft
   (`status.sh concept-<slug>`).
8. De eigenaar zet de pagina live en geeft haar de definitieve slug.

Een kopie mag meteen de definitieve slug krijgen als die nog vrij is: een
uitgeschakelde pagina geeft 404. Zo deed de Geefshop het (2026-12-18).
Met een tijdelijke slug moet de eigenaar later nog hernoemen.

Een sectie met één kop over de hele breedte verwijder je niet met `delsec.js`:
de klik opent de tekst. Gebruik `secselect-margin.js` en `secremove.js`.
