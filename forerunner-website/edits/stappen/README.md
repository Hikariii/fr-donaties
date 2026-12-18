# Stappen

Elke stap draai je vanuit `forerunner-website/` met
`node browser/run.js edits/stappen/<groep>/<stap>.js`. De invoer gaat via
omgevingsvariabelen. "Wijzigt" zegt of de stap iets op de site verandert.

Status: **bewezen** = gebruikt en gecontroleerd in de sessies van
december 2026. **Hulp** = handig, maar alleen voor één situatie gebruikt;
lees de code voordat je hem gebruikt. Alle stappen komen uit die sessies; alleen
de paden en de paginanamen zijn algemeen gemaakt. Na de overzetting is alleen
`controle/ss.js` opnieuw gedraaid. Schrijf in het logboek wanneer een stap na de
overzetting voor het eerst weer werkt.

## pagina/: paneel Pages en de editor openen

Draai deze in het tabblad van `/config/pages`.

| Stap | Invoer | Wijzigt | Status | Wat |
| --- | --- | --- | --- | --- |
| `login-check.js` | | nee | bewezen | Is de eigenaar ingelogd? Toont rijen met CONCEPT. |
| `pages-panel-open.js` | | nee | bewezen | Opent het paneel Pages en toont de rijen. |
| `page-look.js` | `TITLE` `SLUG` | nee | bewezen | Leest de tabs SEO, Social Image en Advanced. |
| `page-nth.js` | `TITLE` `N` [`WANT` `NEW_TITLE` `NEW_SLUG`] | alleen met `NEW_*` | bewezen | Leest de n-de rij met deze titel (`N` telt vanaf 0) (slug, aan/uit). Met `NEW_*`: hernoemt, alleen als de slug `WANT` is en de pagina uit staat. |
| `page-copy.js` | `SRC_TITLE` `SRC_SLUG` | ja | bewezen | Kopieert een pagina en schakelt de kopie meteen uit. |
| `page-disable.js` | `TITLE` `SLUG` | ja | bewezen | Schakelt een pagina uit na controle van de slug. |
| `page-settings-set.js` | `TITLE` `SLUG` `NEW_TITLE` `NEW_SLUG` | ja | bewezen | Zet titels en slug van een **uitgeschakelde** pagina. |
| `page-seo.js` | `TITLE` `SLUG` `STITLE` `SDESC` | ja | bewezen | Zet SEO-titel en -beschrijving en leest ze terug. |
| `page-social.js` | `TITLE` `SLUG` [`IMG`] | met `IMG` | bewezen | Deelafbeelding: zonder `IMG` alleen kijken. |
| `open-edit.js` | `TITLE` `SLUG` | nee | bewezen | Kiest de rij en opent de editor. |
| `open-path.js` | `SQ_PATH` [`LINKS`] | nee | hulp | Opent een pagina of post via het pad en klikt Edit. |
| `reload-edit.js` | | nee | hulp | Herlaadt de beheeromgeving. |
| `exit.js` | | nee | bewezen | Verlaat de editor via de knop "Exit" en meldt open dialogen. |
| `unpreview.js` | | nee | hulp | Terug uit de volledige preview (na Escape in een naamveld). |
| `close.js`, `esc.js` | | nee | hulp | Sluit een dialoog / drukt drie keer Escape. Let op: `esc.js` op `/config/pages` verlaat de beheeromgeving; daarna vindt `run.js` geen tab met `/config` meer (`pages-panel-open.js --tab squarespace.com` herstelt dat). |
| `nav-look.js` | | nee | bewezen | Draai met `--window nav`: hoog venster, toont elke rij met y-positie. |
| `nav-move.js` | `T` `AFTER` | ja | bewezen | Draai met `--window nav`: sleept rij `T` tot net onder `AFTER`, op hetzelfde niveau. Slepen slaat meteen op. Leest de laatste rijen van Main Navigation terug. |

## inhoud/: tekst, links, knoppen

Draai deze met de editor open.

| Stap | Invoer | Wijzigt | Status | Wat |
| --- | --- | --- | --- | --- |
| `inv.js` | [`SLUG`] | nee | bewezen | Alle secties en blokken: id, type, rastervak, maat, begin van de tekst. |
| `fill.js` | `SPEC` `SLUG` [`ONLY`] | ja | bewezen | Vult tekstblokken uit een JSON `{blockId: html}`. Slaat over wat al klopt; vergelijkt tekst en links. Veilig om opnieuw te draaien. |
| `mapids.js` | `OLD` `NEW` `OUT` | nee | bewezen | Een gekopieerde pagina krijgt nieuwe blok-ids. Zoekt de nieuwe ids op via de oude tekst. |
| `classic.js` | `OLD` `HTML` | ja | bewezen | Tekst in een klassieke sectie (buiten Fluid Engine). |
| `btn.js` | `ID` `TEXT` `URL_` | ja | bewezen | Tekst en link van een knop. |
| `ops.js` | `OPS` | ja | bewezen | Tekst vervangen of een woord linken, volgens een lijst. |
| `openblock.js` | `ID` | nee | hulp | Selecteert een blok en opent het paneel. |
| `blur.js` | `ID` | nee | bewezen | Klikt in de padding van de sectie: sluit panelen en bewerken. |
| `codeblock-open.js` | `ID` | nee | bewezen | Selecteert een Code Block, opent de editor (werkbalk `Edit`) en toont de inhoud. |
| `codeblock-set.js` | `FILE` `EXPECT` | ja | bewezen | Vervangt de hele inhoud van het open Code Block door `FILE`, alleen als de oude inhoud `EXPECT` bevat. Leest terug en vergelijkt. Bewaart `codeblock-before.html` en `codeblock-after.html` in de werkmap. Slaat niet op. |
| `stack.js` | `SLUG` `SPEC` | ja | bewezen | Bouwt een kolom met één alinea per tekstblok: nieuwe blokken met de pijltjes op hun plek, rijen naar de tekst. `SPEC` = json `{si,c1,c2,row,items:[{id?,html}],del:[]}`. Alleen desktop. Groeit het raster als een blok onderaan vastloopt. |
| `button-add.js` | `SLUG` `SI` `TEXT` `URL` `RECT` | ja | bewezen | Nieuwe knop in sectie `SI`, met de pijltjes naar `RECT` (r1/c1/r2/c2), tekst en link gezet en teruggelezen. |
| `summary-add.js` | `SLUG` `SI` `TAG` `N` [`COLLECTION`] [`DEBUG`] | ja | bewezen | Nieuw Summary Block: collectie (standaard Posts), tag, lay-out Grid, `N` items. Leest het aantal getoonde items terug. Plaats het blok daarna met de pijltjes. |

## layout/: secties, ankers, telefoon

| Stap | Invoer | Wijzigt | Status | Wat |
| --- | --- | --- | --- | --- |
| `secids.js`, `grid.js`, `gid.js` | [`SEC`] | nee | hulp | Sectie-ids, raster en blokhoogtes. |
| `secset.js` / `secset2.js` | `SECID` | nee | bewezen | Opent de sectie-instellingen (secset2: klassieke sectie). |
| `anchor.js` | `SECID` `A` | ja | bewezen | Zet het anker van de sectie (paneel open via secset). |
| `secbtn.js` | `SECID` `B` [`TIMES`] | ja | bewezen | Werkbalk van de sectie: 0 dupliceren, 2 omhoog, 3 omlaag. |
| `delsec.js` / `delsec2.js` | `SECID` `MUST` | ja | bewezen | Verwijdert één sectie in `<main>`, alleen als `MUST` erin staat. Alleen op een eigen kopie. `delconfirm.js` bevestigt. Faalt als een blok de hele sectie vult: gebruik dan de twee stappen hieronder. |
| `secselect-margin.js` | `SI` | nee | bewezen | Selecteert sectie `SI` (index uit `inv.js`) met een klik in de linkermarge, buiten elk blok. Telt de REMOVE-knoppen. |
| `secremove.js` | `SI` `MUST` | ja | bewezen | Na `secselect-margin.js`: klikt de enige REMOVE-knop en bevestigt, alleen als sectie `SI` `MUST` bevat. |
| `order.js` | `WANT` | ja | bewezen | Volgorde van blokken op de telefoon, voor één sectie. |
| `ord.js` | `ID` `DIR` `N` | ja | hulp | Eén blok omhoog of omlaag op de telefoon. |
| `nudge.js` | `ID` `KEY` `N` [`PRE` `AT`] | ja | bewezen | Schuift een blok met het toetsenbord. |
| `keys.js` | `K` | ja | bewezen | Drukt toetsen in volgorde. |
| `secshrink.js` | `SEC` `ROWS` | ja | bewezen | Maakt een sectie lager door de onderrand te slepen. |
| `blockresize.js` | `OPS` [`STOP`] | ja | bewezen | Sleept de boven- of onderrand van blokken naar een rasterlijn. |
| `refit.js` | `SLUG` `SI` `C1` `C2` `FROM` | ja | bewezen | Desktop: meet de tekstblokken in één kolom vanaf rij `FROM`, geeft elk precies de rijen die de tekst nodig heeft en sluit de kolom aan. |
| `mstack.js` | `SLUG` `IDS` `ROW` `C1` | ja | bewezen | Telefoon: zet blokken van boven naar onder op de eerstvolgende vrije rij; elk blok houdt zijn hoogte. |

## media/

| Stap | Invoer | Wijzigt | Status | Wat |
| --- | --- | --- | --- | --- |
| `photos.js` | `PLACEMENT` `BASE` `SLUG` [`ONLY`] | ja | bewezen | Vervangt foto's en zet de alt-tekst. Slaat blokken over die de foto al tonen. Blok `=<oude-bestandsnaam>` zoekt het blok op de foto. |

## opslaan/

| Stap | Invoer | Wijzigt | Status | Wat |
| --- | --- | --- | --- | --- |
| `save-concept.js` | `SLUG` `HEAD` | ja | bewezen | Slaat een **uitgeschakelde** pagina op. Weigert bij een verkeerde pagina, een live pagina of een gewijzigde footer. |
| `save-live.js` | `SLUG` `HEAD` | ja | bewezen | Slaat een **live** pagina op die in de strategie staat. `HEAD` = de exacte titel. |

## controle/: alleen lezen

| Stap | Invoer | Wat |
| --- | --- | --- |
| `ss.js` | | Schermafbeelding van het venster, aantal dialogen en rijen. |
| `audit.js` | `SLUGS` | Koppen, links, afbeeldingen met alt, tekst, overloop, footer → `audit.json`. |
| `meta.js` | `SLUGS` | Titel, lengte van de beschrijving, og:title, og:image. |
| `gaps.js` | `SLUGS` [`W`] | Lege ruimte van 60 px of meer per sectie. 148 px boven het eerste blok is normaal (vaste kop). |
| `pub.js` | `S` | Secties met anker zoals de bezoeker ze ziet. |
| `tall.js` + `montage.py` | `SLUGS` [`WIDTHS`] | Weergavebladen; gebruik `sheets.sh`. |
| `imgs.js` | `SLUGS` | Elke foto apart, op 1280. |
| `textcompare.py` | `EXPECTED.json` [`AUDIT.json`] | Na `audit.js`: staat elke verwachte kop en alinea op de pagina (MISSING), en staat er tekst die niet verwacht is (EXTRA)? Python, geen browser. |
| `live-diff.py` | `save DIR PATH...` / `check DIR` | Bewaar live pagina's vóór het werk en vergelijk erna tekst, links en foto's in `<main>`. Python, geen browser. |

De controles in `controle/` openen pagina's als beheerder
(`<beheeradres>/<slug>?noredirect`), dus ook uitgeschakelde pagina's.

## Scripts

| Script | Wat |
| --- | --- |
| `page.sh "<titel>" <slug> <spec.json>` | Openen, vullen en opslaan van een conceptpagina, in één keer. |
| `sheets.sh "<slugs>" [breedtes]` | Weergavebladen op 1280, 768 en 390. Een iframe van go.forerunner.nl blijft hier leeg (beheer-URL); controleer die met `go-forerunner/controle/`. |
| `status.sh <slug> ...` | Publieke status (200/404), doorverwijzing en sitemap. |
