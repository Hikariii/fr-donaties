# SEO voor forerunner.nl

Dit deel van `forerunner-website/` beschrijft hoe we SEO-werk doen voor
www.forerunner.nl (Squarespace 7.1): meten, bevindingen vastleggen, fixen en
opnieuw meten. Het is de methode, niet de uitkomsten van één ronde. De
uitkomsten van november en december 2026 staan in `.plan/` van de eigenaar en
niet in git.

## Wat staat waar

| Pad | Inhoud |
| --- | --- |
| `bronnen/search-console.md` | Google Search Console: openen, navigeren, exporteren |
| `bronnen/bing.md` | Bing Webmaster Tools: idem, plus URL-indiening en Site Scan |
| `bronnen/ahrefs.md` | Ahrefs Webmaster Tools: Site Audit en Site Explorer |
| `scan/` | Python-hulpmiddelen om de live site te crawlen en twee crawls te vergelijken (alleen standaardbibliotheek) |
| `controle.md` | Hoe je live controleert dat een fix gewerkt heeft |
| `LOGBOEK.md` | Eén regel per werkblok, alleen lessen over de methode |

Verwante delen:

- `../README.md` en `../REGELS.md`: algemene werkwijze en regels voor de hele map.
- `../browser/`: de gedeelde Playwright-runner. Start een stap met
  `node browser/run.js <stap.js> --window <label>`.
  Chrome draait met CDP op poort 9333; de eigenaar logt zelf in. Labels voor
  vensters: `sq` (Squarespace), `gsc`, `bing`, `ahrefs`.
- `../edits/`: aanpassingen in Squarespace zelf. Daar staat ook de edit-strategie.

## De cyclus van een SEO-ronde

1. **Meten.** Lees de drie tools (Search Console, Bing, Ahrefs) en crawl de
   live site met `scan/`. Alleen lezen. Sla ruwe exports op in de datamap
   (zie hieronder).
2. **Bevindingen.** Schrijf per bron een kort rapport met cijfers, datum en
   wat je niet hebt kunnen controleren. Zet naast elk probleem: *fix*,
   *platform* (Squarespace doet dit zelf, niets aan te doen) of
   *eigenaar beslist*. Veel meldingen zijn platform: meerdere H1 op lijstpagina's,
   `/s/*.pdf` die doorsturen, lege categoriepagina's, trage eerste respons.
3. **Fixplan.** Zet de fixes in een lijst met per fix: waar, wat, hoe je het
   controleert. Kleine, mechanische fixes mogen eerst. Alles met een keuze
   gaat naar de eigenaar.
4. **Fixes.** Voer ze uit via `../edits/`. Leg eerst de edit-strategie vast
   (op een ongepubliceerde kopie of direct live, wel of niet foto's
   controleren) en werk dan volgens die strategie.
5. **Opnieuw meten.** Controleer live (zie `controle.md`), laat de tools
   opnieuw crawlen (Ahrefs, Bing Site Scan, `scan/diff.py`) en vergelijk met
   de vorige ronde. Schrijf een regel in `LOGBOEK.md`.

Bing en Google hebben tijd nodig. Reken op dagen tot een week voordat nieuwe
cijfers iets zeggen.

## Waar data naartoe gaat

Alle data staat in `.plan/` in de hoofdmap van de repository, nooit in git:

- exports (CSV, JSON) van Search Console, Bing en Ahrefs;
- crawls van de live site en vergelijkingen;
- rapporten per datum, bijvoorbeeld `gsc-2026-12-14.md`.

De hulpmiddelen in `scan/` schrijven naar de map in de omgevingsvariabele
`FR_SEO_DATA`. Standaard is dat `.plan/seo-data` (in de repo-hoofdmap, via de
symbolische koppeling van een worktree). Dit document en de code verwijzen
niet naar bestanden in `.plan/`: die bestaan alleen op de machine van de
ontwikkelaar. Zet persoonsgegevens uit exports (namen, e-mailadressen van
accounts) niet in rapporten.

## Regels

- **Alleen lezen** in Search Console, Bing en Ahrefs, tenzij de eigenaar om
  een concrete actie vraagt. Voorbeelden van zulke acties: URL's indienen,
  een sitemap indienen, "Indexering aanvragen", een wijziging van adres,
  een nieuwe crawl of scan starten, een site toevoegen. Leg vast wat de
  eigenaar precies goedkeurde (welke URL's, hoeveel) en doe niet meer dan dat.
- **Geen verzonnen feiten.** Schrijf alleen op wat je gezien hebt, met bron
  en datum. Scheid "gezien" van "afgeleid". Een gegeven dat je niet kon
  lezen is "niet gecontroleerd", niet "geen probleem".
- **Eén verzoek per seconde** naar de live site. Krijg je een 429? Stop,
  wacht, en noteer de uitkomst als "niet gecontroleerd". Een leeg resultaat
  na een 429 is geen bewijs. Meer dan ongeveer 100 snelle verzoeken geeft een 429.
- **Wijzigingen van mensen tellen als bedoeld.** Als iemand de site heeft
  aangepast, draai je dat nooit terug en meld je het niet als fout. Verschilt
  een controle door zo'n wijziging, kijk dan eerst naar de tekst die veranderd
  is voordat je iets aan jezelf toeschrijft.
- **Pagina's van anderen**: controleer of een andere sessie dezelfde pagina
  open heeft voordat je hem bewerkt (`curl localhost:9333/json` toont de tabbladen).
- **Niet omzeilen.** Staat een bot-controle, login of een limiet in de weg,
  meld dat. Omzeil het niet.
- Code en commentaar in code zijn Engels; documenten zijn Nederlands.

## Een nieuwe ronde starten

1. Lees het laatste rapport in `.plan/` en de laatste regels van `LOGBOEK.md`.
2. Open de vensters (`sq` hoeft alleen als je wilt editen). Controleer eerst of
   je nog ingelogd bent.
3. Haal de cijfers op volgens `bronnen/` en sla ze op met de datum in de naam.
4. Vergelijk met de vorige ronde en schrijf het rapport.
