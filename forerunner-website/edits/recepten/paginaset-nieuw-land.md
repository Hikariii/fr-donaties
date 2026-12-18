# Een set pagina's voor een nieuw land of project

Het korte pad, geleerd op Myanmar (2026-12-17): een startpagina plus drie tot
zeven activiteitenpagina's, gebouwd van de live Paraguay-pagina's. Het
uitgewerkte voorbeeld staat in `Forerunner/.plan/landproject/myanmar/` (BRIEF,
DECISIONS, DOUBTS, FINAL-CHECK).

## Volgorde

1. **Eerst het definitieve tekstdocument.** De paginalijst daarin bepaalt
   hoeveel pagina's er nodig zijn. De eerste set van vijf moest er zeven worden.
2. **Eigen gegevens verzamelen**, parallel in sub-agents: website, Drive,
   context, foto's. Eén uitvoerbestand per agent, met bronnen. Een sub-agent
   mag de Squarespace-tab niet aanraken.
3. **Edit-strategie en één vraagronde**: naam van het project, projectcode voor
   de donatielink, aantal pagina's, welke activiteiten actief zijn, is er
   kindsponsoring, welke foto de leider toont, welke nieuwsposts veilig zijn,
   tweede knop, toestemming voor foto's, privacyregels. Daarna werken zonder
   vragen; de eigenaar controleert aan het eind.
4. **Sjabloon per activiteit** kiezen op het materiaal, niet op het onderwerp
   (tabel hieronder).
5. **Startpagina en één activiteitenpagina per sjabloon** maken van het live
   voorbeeld (`page-copy.js`), uitschakelen. De rest kopieer je van je eigen
   uitgeschakelde pagina's.
6. **Blokken inventariseren** (`inv.js`) en woorden per blok tellen. Teksten
   op die lengte schrijven.
7. **Teksten per script** uit het brondocument naar een spec, zodat de tekst
   letterlijk is. Dan `page.sh` per pagina.
8. **Wat anders is**: kindsponsorsectie, knoppen, ankers, verhalentag, video's.
9. **Foto's en alt-teksten**, SEO-velden, deelafbeelding.
10. **Telefoon**, dan de eindcontrole (`sheets.sh`, `audit.js`, `gaps.js`,
    `status.sh`). Buitenstaande gegevens (ChatGPT) komen als laatste en winnen
    als feiten verschillen.

Houd vanaf het begin `DOUBTS.md` bij in `.plan/`.

## Sjablonen (Paraguay)

| Sjabloon | Ruimte voor tekst | Goed voor |
| --- | --- | --- |
| cree | lang, 9 blokken, getuigenis op donker | training, school |
| missionbase | ongeveer 560 woorden | kerken, netwerk |
| kinderhandel | ongeveer 1000 woorden, verhaal in stappen | hulp, achtergrondverhaal |
| venezuela | ongeveer 380 woorden, met knop | activiteit met weinig materiaal |

## Op elke landpagina vervangen

- Donatielink (projectcode): twee plekken op de startpagina en de linkrij van
  elke activiteitenpagina.
- Verhalenblok: de filter voegt tags toe, dus zet de oude tag uit. Gebruik de
  tag in kleine letters.
- Maillink: adres, onderwerp en tekst.
- Ankers: `kindsponsoring` staat in Paraguay op de verkeerde sectie;
  `verhalen` hoort op de sectie met de kop.
- Beide video's, alle foto's en alt-teksten, SEO-titel en -beschrijving,
  deelafbeelding.

## Schrijven

- Alleen feiten met een bron. Typische fouten van een eerste versie: gevoelens
  van deelnemers, "ze kennen elkaar persoonlijk", een programma beschreven
  vanuit één gebeurtenis. Lees daarop terug.
- Geen "dit jaar" of "onlangs". Schrijf het jaartal.
- Lees de originele posts opnieuw voor citaten. Samenvattingen van sub-agents
  korten ze in.
- Open elke gelinkte post en zoek naar achternamen en plaatsnamen voordat je
  linkt.
- Gebruik in teksten de definitieve slugs (`/myanmar-bijbeltraining`).

## Foto's

- De eigenaar kan Google Foto-albums openen in de Playwright-browser. Een
  sub-agent downloadt de zip, maakt contactbladen en kiest per plek.
- Nooit een foto naast een tekst waarbij de lezer denkt "dat is deze persoon"
  (getuigenis, zendelingen). Een foto van achteren is de veilige keuze.
