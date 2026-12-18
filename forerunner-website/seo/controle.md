# Live controleren na een fix

De editor van Squarespace liegt soms: hij toont niet wat er live staat. Een
fix telt pas als je hem op de publieke pagina hebt gezien. Dit document
beschrijft hoe.

## Eerst: de "voor"-kopie

Maak vóór je iets aanpast een snapshot van elke pagina die je gaat raken.
Daarna kun je "voor" en "na" vergelijken en bewijzen dat de tekst niet is
veranderd.

```
python3 forerunner-website/seo/scan/page_snapshot.py \
    https://www.forerunner.nl/werkwijze https://www.forerunner.nl/kerken \
    --out "$FR_SEO_DATA/controle/voor-werkwijze-kerken.json"
```

Na de fix dezelfde URL's naar een tweede bestand, dan:

```
python3 forerunner-website/seo/scan/page_snapshot.py --diff voor.json na.json
```

De uitvoer is leeg ("no differences") als alleen het versienummer van de
og:image is veranderd. Anders zie je per pagina welk veld verschilt: titel,
description, canonical, og:image, H1, H2, links in `<main>`, lege alt-teksten
of de hoofdtekst.

## Hoe de controle werkt

- **curl met browser-user-agent.** Squarespace en het CDN antwoorden anders op
  een kale curl. Gebruik een gewone browser-UA en een cache-buster
  (`?cb=<tijd>`), anders krijg je een oude kopie. `page_snapshot.py` doet beide.
  Met de hand: `curl -s -A 'Mozilla/5.0 ...' 'https://www.forerunner.nl/pad?cb=123'`.
- **Eén verzoek per seconde.** Een 429 betekent: stop, wacht, noteer "niet
  gecontroleerd". Een leeg resultaat na een 429 is geen bewijs. Voor veel
  pagina's (meer dan ongeveer 100) werk je in porties met pauzes.
- **Parse `<main>`**, niet de hele pagina. Header en footer wisselen op elke
  pagina en zijn dezelfde voor de hele site. Lees: `<title>`, meta description,
  canonical, `og:image`, H1 en H2, alle links in `<main>` en de hoofdtekst.
- **Vergelijk de hoofdtekst zonder witruimte.** Als je tekstknopen met een spatie
  samenvoegt, voegt een linkgrens een spatie toe en lijkt de tekst veranderd. Haal alle
  witruimte weg voor de vergelijking. Sla `<style>` en `<script>` over.
- **Voor een "tekst ongewijzigd"-claim**: de whitespace-genormaliseerde hoofdtekst voor en na moet gelijk zijn.
  Bij toegevoegde links moet de zichtbare tekst gelijk zijn en mag alleen de lijst `href` één
  extra item hebben.
- **Na elke bewaring** kijk je ook naar de kop (aantal H1), de footer (niet per ongeluk
  veranderd) en een render op 1280 en 390 pixels breed.
- **Pas op voor wijzigingen van anderen.** Een verschil in tekst of links kan van iemand anders
  komen. Kijk wat er veranderd is voordat je het aan je eigen werk toeschrijft, en draai het nooit terug.

## Valkuilen

### Het dubbele alt-attribuut

Een live `<img>` van Squarespace heeft vaak twee alt-attributen:
`alt="echte tekst" ... alt=""`. Browsers gebruiken het **eerste**. Een
Python-`HTMLParser` met `dict(attrs)` houdt het **laatste** en meldt dan
onterecht lege alt-teksten. Gebruik "first wins" (`d.setdefault(k, v)`). Een eerste
scan op deze manier schrapte de lijst van ongeveer 80 naar 36 afbeeldingen.
Het is niet bekend hoe Bing het leest; een Site Scan kan de fix daarom
niet altijd bevestigen.

Wat geen alt-veld heeft (niet najagen, wel melden):

- achtergrondafbeeldingen van secties (klasse `section-background`);
- de dia's van de slideshow op de homepage;
- uitgelichte afbeeldingen en miniaturen op categorie- en tagpagina's, en de auteursavatar.

De editor werkt `img.alt` niet bij na het typen. Controleer altijd met curl:
de live pagina heeft de nieuwe alt na ongeveer 8 seconden.

### og:image en het tijdstempel

Als je een bericht bewaart, verhoogt Squarespace het 13-cijferige versienummer
in de og:image-URL (zelfde bestand, nieuwe versie). Dat is geen gewijzigde
afbeelding. Maskeer de cijfers bij het vergelijken
(`mask_ts` in `page_snapshot.py`).

Daarnaast schrijft Squarespace in de `<head>` soms `http://static1.squarespace.com/...`
in og:image, thumbnailUrl, `image_src` en JSON-LD. Een naïeve grep op "geen
http://-afbeelding" faalt daardoor; afbeeldingen in de body slagen. Dit is platformuitvoer
en geen fout van ons.

Posten en projecten zonder uitgelichte afbeelding kunnen bij een bewaring hun
deelafbeelding verliezen. Controleer og:image voor en na elke bewaring van zo'n
item. Herstel via het tabblad Social Image van het item (zie `../edits/`).

### De sitemap loopt achter

Na het uitschakelen of verwijderen van een pagina geeft de URL binnen seconden een 404,
maar de sitemap kan hem nog lang tonen (een verwijderd bericht stond na 30
minuten nog in de sitemap). Squarespace bouwt de sitemap zelf; er is geen handmatige
bewerking. Controleer de sitemap pas na een dag. Google en Bing laten een 404-URL zelf
vallen.

### Andere dingen die anders lijken dan ze zijn

- Squarespace-URL-mappings maken van relatieve doelen `http://www...`: er is een extra hop.
  Niet te fixen in de editor.
- `/home` staat in de sitemap met canonical `/`; dat is Squarespace' standaard.
- Het sitemap-totaal verandert met enkele URL's wanneer Squarespace hem opnieuw bouwt; zoek eerst
  het verschil voor je het een fout noemt.
- Cachetijd: een trage eerste respons bij een koude cache is geen regressie.

## Controlelijst na een fix

1. De pagina antwoordt 200, de titel is niet leeg, de canonical wijst naar de
   pagina zelf op `https://www.forerunner.nl`.
2. Precies één H1 waar dat de bedoeling was; geen verspringende koppen
   (een layout-wissel in de editor kan H2 in H3 of H1 veranderen).
3. De hoofdtekst is gelijk (zonder witruimte), tenzij de tekst de bedoelde wijziging was.
4. Links in `<main>`: alleen de bedoelde wijzigingen.
5. og:image gelijk (gemaskeerd) en description/titel gelijk, tenzij bedoeld.
6. Alt-teksten: telling vóór en na, eerste attribuut telt.
7. Schermafbeeldingen op 1280 en 390 pixels breed zonder zichtbare breuk.
8. Vastgelegd in `LOGBOEK.md` als er iets van de methode te leren viel.
