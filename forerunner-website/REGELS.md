# Regels voor werk aan forerunner.nl

Deze regels gelden voor elk deel: edits, SEO en go.forerunner.nl. Een
edit-strategie (zie `edits/README.md`) kan iets toestaan, maar nooit iets uit
"Nooit" hieronder.

## Nooit

- Op `PUBLISH` klikken.
- Een pagina, post of sectie van een ander verwijderen. Verwijderen van een
  sectie mag alleen op een conceptpagina die je zelf maakt, met de stap die de
  tekst controleert (`layout/delsec.js`).
- De globale header of footer wijzigen, tenzij de opdracht precies dat vraagt.
  Een klik op de footer opent "Editing Site Footer – Global". Druk dan op
  Escape en kijk naar het label in de kop.
- In een inlogscherm typen. De eigenaar logt zelf in.
- Een wijziging terugdraaien die je niet zelf hebt gemaakt. Ook een mens
  bewerkt de site. Een wijziging die niet in ons logboek staat, is bedoeld.
  Meld die alleen als iets meetbaar stuk is (een 404, een afgekapt formulier,
  een verdwenen deelafbeelding), en draai niets terug.
- Een geblokkeerde stap via een omweg toch doen. Meld de blokkade en wacht.
- Feiten verzinnen. Bedragen, percentages, fiscale en juridische zinnen,
  namen en de stand van een project komen uit de site, het brondocument of een
  bron die de eigenaar noemt.

## Altijd

- Begin een opdracht in Squarespace met een edit-strategie die de eigenaar
  goedkeurt. Werk daarna binnen die strategie, zonder tussendoor te vragen.
  Valt een stap buiten de strategie, stop dan en vraag.
- Eén actie per stap. Lees daarna terug wat er staat en kijk naar de
  schermafbeelding.
- Controleer vóór een klik dat je op de goede pagina en het goede veld bent.
  Twee pagina's kunnen dezelfde naam hebben: vergelijk de slug. Stop met
  `ABORT` als het niet klopt.
- Maak een before-kopie van wat je gaat wijzigen (tekst, links, SEO-velden)
  en vergelijk na het opslaan.
- Controleer na het opslaan publiek: de status van het adres, de tekst en de
  links in `<main>`, en de pagina op 390 en 1280 pixels breed.
- Een nieuwe pagina is eerst uitgeschakeld. Controleer met
  `edits/stappen/status.sh <slug>` dat het adres een 404 geeft.
- Publieke controles: één verzoek per seconde (curl: één per twee seconden),
  met een gewone browser-user-agent. Een 429 betekent "niet gecontroleerd",
  niet "goed".
- Schrijf na elk blok werk een regel in het logboek van het deel.

## Toestemmingen die al gegeven zijn

- Wijzigingen aan de iframes van go.forerunner.nl in Code Blocks (titel, id,
  hoogte, het script voor de hoogte) mag je opslaan zonder opnieuw te vragen.
  Gebruik wel een before-kopie, lees het veld terug en controleer live op 390
  en 1280 pixels (`go-forerunner/controle/iframes.js`). Gegeven op 2026-11-24.

## Samenwerken met andere agents

- Kijk met `curl -s localhost:9333/json` welke tabbladen open zijn voordat je
  een pagina opent. Een andere agent kan dezelfde pagina open hebben.
- Werk in een eigen venster (`--window <label>`) als je naast een ander werkt.
- Zet je tabblad op `about:blank` als je een editor verlaat.
