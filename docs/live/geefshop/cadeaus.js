// LIVE: de cadeaus van de Geefshop. Lees docs/live/README.md.
//
// De cadeaus, teksten en foto's komen uit het concept "Forerunner Geefshop".
// Een cadeau zonder bedrag staat nog niet in de winkel; met ?test zie je het
// wel, met "Bedrag volgt".
//
// Een cadeau:
//   id           uniek; ook het adres van de detailpagina (#cadeau/<id>)
//   land         het land, ook het filter bovenaan
//   projectcode  de projectcode voor de backend
//   bedrag       met een punt als decimaalteken, minimaal 5 ('35'); null: volgt
//   titel        de titel op de kaart
//   kop          (optioneel) de kop van de detailpagina; anders de titel
//   naam         de naam in het formulier ('Voedselpakket Paraguay')
//   tekst        één zin op de kaart
//   verhaal      (optioneel) alinea's op de detailpagina; anders de tekst
//   foto         img/<id>.jpg, vierkant
//   fotoGroot    (optioneel) een staande foto voor de detailpagina
//
// De volgorde hier is de volgorde in de winkel: de landen en de bedragen
// wisselen elkaar af, in rijen van vier. Het filter van een land toont het
// hoogste bedrag eerst. De volgorde waarin de landen voor het eerst voorkomen,
// is de volgorde van het filter.

export const CADEAUS = [
  {
    id: 'india-bijbels-liedboeken', land: 'India', projectcode: 'FR201', bedrag: '50',
    titel: 'Vijf Bijbels en liedboeken', naam: 'Vijf Bijbels en liedboeken India',
    tekst: 'Steun jonge kerken met Bijbels en liedboeken, voor geloof en zang.',
    verhaal: [
      'In de afgelegen heuveldorpen van India leefde de Kuvi-stam vanuit animistische tradities. In de afgelopen dertig jaar maakte het lokale team van Grace Mission het evangelie bekend in dorpen waar mensen er nog niet eerder mee in aanraking waren gekomen. De kerkjes die daaruit zijn ontstaan, bestaan uit gelovigen van de eerste generatie. Grace Mission leidt plaatselijke voorgangers op om deze gemeenten te leiden.',
      'Met jouw gift krijgt een Kuvi-gemeente vijf Bijbels en vijf liedboeken. Zo kunnen gelovigen tijdens hun bijeenkomsten samen uit de Bijbel lezen en zingen.',
    ],
  },
  {
    id: 'paraguay-huisje', land: 'Paraguay', projectcode: 'FR430', bedrag: '250',
    titel: 'Een huisje opknappen', naam: 'Huisje opknappen Paraguay',
    tekst: 'Help een gezin hun woonplek te verbeteren.',
    verhaal: [
      'Bij huisbezoeken in Ciudad del Este zien Jacob, Nathaly en het team van Gebed & Zending hoe gezinnen wonen. In 2026 hielpen ze bijvoorbeeld een gezin met een zwaar gehandicapt zoontje, bij wie ook binnen alles nat werd als het regende. Voor hen kon het team een stenen huis bouwen, waar ze bij een flinke bui droog blijven. Zo zijn in de afgelopen jaren al meer huisjes opgeknapt (nieuw dak, gaten dichten, toilet erbij bouwen) of herbouwd.',
      'Met jouw gift help je mee om de woning van een gezin op te knappen. Zo kan het team samen met het gezin aanpakken wat hun huis het hardst nodig heeft.',
    ],
  },
  {
    id: 'myanmar-noodhulp', land: 'Myanmar', projectcode: 'FR202', bedrag: '15',
    titel: 'Een noodhulppakket', naam: 'Noodhulppakket Myanmar',
    tekst: 'Drinkwater en eerste levensbehoeften bij nood.',
    verhaal: [
      'Sinds 2021 helpt David Lawma met het team van Divine Mission mensen die door het geweld in Myanmar hun huis moesten verlaten. Toen de aardbeving van maart 2025 grote schade aanrichtte, bracht het team ook drinkwater en voedsel naar zwaar getroffen en moeilijk bereikbare plekken. In Myanmar zijn ook met regelmaat overstromingen waarbij David hulp uitdeelt aan de getroffen bevolking.',
      'Met jouw gift help je een noodhulppakket mogelijk te maken. Zo kan het lokale team iemand die plotseling zonder voorraden zit helpen aan drinkwater en andere eerste levensbehoeften.',
    ],
  },
  {
    id: 'congo-geboortezorg', land: 'Congo', projectcode: 'FR132', bedrag: '100',
    titel: 'Zorg bij de geboorte', naam: 'Geboortezorg Congo',
    tekst: 'Draag bij aan een maand verpleegkundige zorg in de kliniek, voor moeders, baby\'s en iedereen die zorg nodig heeft.',
    verhaal: [
      'In een wijk in Goma waar medische zorg voor veel gezinnen moeilijk bereikbaar is, opende Action Uruma in 2024 de kliniek Uzima Tele. Zwangere vrouwen kunnen er terecht voor zorg en om te bevallen. Het team helpt er ook zieke kinderen en andere patiënten uit de wijk.',
      'Met jouw gift draag je bij aan een maand verpleegkundige zorg. Zo help je de kliniek om moeders en baby’s rond de bevalling dicht bij huis te verzorgen.',
    ],
  },
  {
    id: 'kosovo-hout', land: 'Kosovo', projectcode: 'FR205', bedrag: '50',
    titel: 'Een kuub hout', naam: 'Een kuub hout Kosovo',
    tekst: 'Een kubieke meter hout: een warm huis voor een gezin of oudere in de winter.',
    verhaal: [
      'In en rond Gjakova bezoeken Metush en Nora met hun team gezinnen die moeite hebben om rond te komen, vaak Roma-gezinnen. In de winter helpen ze onder meer met brandhout, omdat het in Kosovo bitter koud kan worden. Soms vriest het wel 20 graden. Vooral voor arme gezinnen en eenzame ouderen is voldoende brandhout vaak niet te betalen, terwijl het letterlijk van levensbelang is tijdens de koude winter.',
      'Met jouw gift krijgt een gezin of oudere één kubieke meter brandhout. Daarmee kan thuis de kachel branden op koude dagen.',
    ],
  },
  {
    id: 'paraguay-dokter', land: 'Paraguay', projectcode: 'FR430', bedrag: '50',
    titel: 'Bezoek aan dokter of tandarts', naam: 'Bezoek aan dokter of tandarts Paraguay',
    tekst: 'Zorg van een dokter of tandarts voor een kind dat het nodig heeft.',
    verhaal: [
      'In wijken als San Roque en Remansito leren Jacob en Nathaly met het team van Gebed & Zending gezinnen persoonlijk kennen. Tijdens hun huisbezoeken ziet het team wanneer de gezondheid van een kind extra aandacht vraagt. Vaak zijn extra medische kosten niet te dragen voor deze arme gezinnen, waardoor relatief kleine medische problemen heel grote gevolgen kunnen hebben. Het team helpt daarom graag bij een bezoek aan de tandarts, het ziekenhuis of de dokter, of bij de aankoop van medicatie.',
      'Met jouw gift help je de kosten van een bezoek aan een dokter of tandarts te betalen. Zo kunnen ouders met hun kind hulp zoeken wanneer onderzoek of behandeling nodig is.',
    ],
  },
  {
    id: 'india-schoolgeld', land: 'India', projectcode: 'FR230', bedrag: '150',
    titel: 'Schoolgeld voor een heel jaar', naam: 'Schoolgeld voor een heel jaar India',
    tekst: 'Een kind uit Grace Home gaat een heel jaar naar school.',
    verhaal: [
      'Veel kinderen die bij Grace Home wonen, komen uit afgelegen heuveldorpen waar onderwijs moeilijk bereikbaar is. Bij Grace Home zorgt een Indiase familie voor een veilig thuis en krijgen de kinderen de mogelijkheid om naar school te gaan.',
      'Met jouw gift betaal je het schoolgeld voor één kind voor een heel jaar. Zo krijgt het kind de tijd om verder te leren en te ontdekken wat het later wil doen. Sommige jongeren uit Grace Home willen bijvoorbeeld leraar worden en in hun eigen dorp lesgeven.',
    ],
  },
  {
    id: 'myanmar-bijbels', land: 'Myanmar', projectcode: 'FR202', bedrag: '25',
    titel: 'Vijf Bijbels uitdelen', naam: 'Vijf Bijbels Myanmar',
    tekst: 'Help mensen om zelf Gods Woord te ontdekken.',
    verhaal: [
      'Voor veel deelnemers aan de Bijbeltrainingen van Divine Mission is een eigen Bijbel iets nieuws. Bijbels zijn schaars in Myanmar en er is moeilijk aan te komen. Het Woord van God is ontzettend kostbaar en vol bemoediging en wijsheid om hun jonge geloof te doen groeien. Tijdens de lessen lezen ze samen en bespreken ze wat de tekst voor hun leven betekent. Daarna nemen ze hun Bijbel mee om thuis verder te lezen en bij bezoeken aan anderen te gebruiken.',
      'Met jouw gift kan het team van David Lawma vijf Bijbels uitdelen. Zo krijgen vijf mensen in Myanmar de gelegenheid om zelf Gods Woord te lezen.',
    ],
  },
  {
    id: 'congo-naaimachine', land: 'Congo', projectcode: 'FR132', bedrag: '150',
    titel: 'Een naaimachine', naam: 'Naaimachine Congo',
    tekst: 'Een naaimachine voor de naaitraining: een vak voor de toekomst.',
    verhaal: [
      'Bij Action Uruma in Goma volgen vrouwen die door het geweld hun woonplaats moesten verlaten een naaiopleiding. Zes maanden lang oefenen ze met kleding maken, verstellen en repareren. Wie de opleiding afrondt, krijgt een eigen machine mee om thuis opdrachten aan te nemen en een inkomen op te bouwen.',
      'Het project wil de positie van kwetsbare vrouwen in en rond Goma duurzaam versterken. In de opleiding leren zij een praktisch vak waarmee zij zelf inkomen kunnen genereren. De training vergroot hun economische zelfstandigheid, zelfvertrouwen en mogelijkheden om voor hun gezin te zorgen.',
      'Tegelijkertijd heeft de training een verbindend doel. Vrouwen uit verschillende achtergronden en gemeenschappen volgen samen les. Zij leren elkaar kennen, horen elkaars verhalen, helpen elkaar tijdens de training en vieren samen hun vooruitgang. In een regio die al jarenlang wordt gekenmerkt door conflict, ontheemding en onderlinge spanningen wil Action Uruma zo bijdragen aan herstel van vertrouwen en verbinding tussen gemeenschappen.',
      'Daarom draagt het project de naam <i lang="fr">Recoudre nos communautés</i> – Onze gemeenschappen weer aan elkaar hechten. Door individuele vrouwen sterker te maken, wil Action Uruma tegelijk bijdragen aan sterkere en meer verbonden gemeenschappen.',
      'Met jouw gift komt er een extra lesmachine bij. Daardoor hoeven deelnemers minder lang op een machine te wachten en krijgen ze meer tijd om zelf te oefenen.',
    ],
  },
  {
    id: 'kosovo-meel', land: 'Kosovo', projectcode: 'FR205', bedrag: '15',
    titel: 'Een zak meel', naam: 'Zak meel Kosovo',
    tekst: 'Meel om brood te bakken voor een gezin in een dorp bij Gjakova.',
    verhaal: [
      'Nora en Metush komen met hun team geregeld in de dorpen rond Gjakova voor Bijbelclubs en huisbezoeken. Doordat ze vaker terugkomen, kennen ze de gezinnen persoonlijk. De armoede is zo groot, dat zelfs een dagelijkse maaltijd in veel Roma-gezinnen niet vanzelfsprekend is. Daarom kan een zak meel voor veel gezinnen een grote hulp zijn, zodat zij brood kunnen bakken en te eten hebben.',
      'Met jouw gift krijgt een gezin een zak meel. Daarmee kunnen ouders thuis brood bakken voor de maaltijden van hun gezin.',
    ],
  },
  {
    id: 'paraguay-voedselpakket', land: 'Paraguay', projectcode: 'FR430', bedrag: '30',
    titel: 'Voedselpakket voor een gezin', kop: 'Geef een gezin een voedselpakket',
    naam: 'Voedselpakket Paraguay',
    tekst: 'Een voedselpakket geeft een gezin rust en houvast.',
    verhaal: [
      'Het team van Gebed & Zending bezoekt gezinnen in wijken in en rond Ciudad del Este, zoals San Roque en Minga Guazú. Bij die huisbezoeken leert het team de ouders en kinderen kennen. Bij veel gezinnen heerst extreme armoede, waardoor zelfs in de basisbehoeften niet kan worden voorzien. Als deze kinderen en gezinnen een sponsor krijgen, kunnen ze een maandelijks voedselpakket en andere hulp ontvangen. Er komen echter ook regelmatig noodgevallen langs waarbij (nog) geen sponsor is. Ook deze gezinnen wil het team graag voedsel brengen.',
      'Met jouw gift krijgt een gezin een pakket met basisproducten. Daarmee kunnen ouders thuis maaltijden klaarmaken en houden ze wat meer ruimte over voor andere dagelijkse uitgaven.',
    ],
    fotoGroot: 'img/paraguay-voedselpakket-groot.jpg',
  },
  {
    id: 'india-menstruatieset', land: 'India', projectcode: 'FR230', bedrag: '15',
    titel: 'Menstruatieset tienermeisje', naam: 'Menstruatieset tienermeisje India',
    tekst: 'Een tienermeisje kan elke dag naar school, ook als ze ongesteld is.',
    verhaal: [
      'Voor een tienermeisje in een afgelegen gebied in India is een menstruatieset lang niet altijd binnen bereik. Wie tijdens haar menstruatie de juiste spullen bij de hand heeft, kan naar school blijven gaan. Daardoor hoeven deze meisjes niet elke maand enkele dagen onderwijs te missen.',
      'Met jouw gift krijgt een tienermeisje in Grace Home een eigen menstruatieset. Het team van Grace Mission geeft in de dorpen ook voorlichting over menstruatie en hygiëne, zodat ook meisjes daar beter weten hoe ze voor zichzelf kunnen zorgen.',
    ],
  },
  {
    id: 'india-kleding', land: 'India', projectcode: 'FR230', bedrag: '25',
    titel: 'Set nieuwe kleding voor een kind', naam: 'Set nieuwe kleding India',
    tekst: 'Nieuwe kleren voor een kind in Grace Home.',
    verhaal: [
      'In Grace Home wonen (wees)kinderen voor wie het niet vanzelfsprekend is dat zij genoeg eten of kleding hebben. Deze kinderen komen uit een achtergrond van extreme armoede. De Indiase familie die dagelijks zorgt voor de kinderen heeft een groot hart, maar niet voldoende geld om al deze kinderen te onderhouden. Ze geven de kinderen onderdak en liefde, maar voor kleding en andere kosten zijn ze afhankelijk van wat God voorziet.',
      'Met jouw gift krijgt een kind een set nieuwe kleren om te dragen op school, thuis en tijdens het spelen.',
    ],
  },
  {
    id: 'congo-beroepsonderwijs', land: 'Congo', projectcode: 'FR132', bedrag: '40',
    titel: 'Een maand beroepsonderwijs', naam: 'Een maand beroepsonderwijs Congo',
    tekst: 'Een maand beroepsonderwijs voor een kind op de middelbare school.',
    verhaal: [
      'Op de Mozesschool in Kashongolere kunnen leerlingen na de basisschool verder leren. In 2026 kwam er een derde jaar voortgezet onderwijs bij. Een vakdocent geeft de oudere leerlingen praktijkles in de bouw, zodat ze naast algemene vakken ook met hun handen leren werken.',
      'Action Uruma is in 2015 gestart met het aanbieden van onderwijs aan kinderen in dit dorp. Action Uruma richt zich hierbij op de meest kwetsbare kinderen, wier ouders niet over de middelen beschikken om schoolgeld of schoolbenodigdheden te betalen. Action Uruma verzorgt basisonderwijs en is ook gestart met een middelbare school. De eerste twee jaar vormen een theoretische basis, waarna vanaf het derde jaar praktische beroepsopleidingen worden aangeboden. Op dit moment is er een opleiding die gericht is op de bouwsector.',
      'In 2026 volgen elf leerlingen in het derde leerjaar een opleiding tot bouwvakker. Hiermee worden zij voorbereid op werk in de bouwsector, zodra zij na een schooltraject van in totaal zes jaar hun opleiding afronden.',
      'Met jouw gift betaal je een maand beroepsonderwijs voor één leerling. De vaardigheden die jongeren op school oefenen, kunnen hen later helpen om werk te vinden en zelf inkomen te verdienen.',
    ],
  },
  {
    id: 'paraguay-kleding', land: 'Paraguay', projectcode: 'FR430', bedrag: '15',
    titel: 'Set kleding voor een kind', naam: 'Set kleding voor een kind Paraguay',
    tekst: 'Warme, nieuwe kleding voor een kind.',
    verhaal: [
      'Nieuwe kleren kopen is lastig als er thuis al bijna geen geld voor voldoende voedsel is. Het team van Gebed & Zending kent gezinnen in Ciudad del Este via huisbezoeken en activiteiten in de wijk. In 2026 kregen twintig kinderen via het team bijvoorbeeld een schooluniform en de spullen die ze nodig hadden om naar school te gaan. Het team ziet vaak dat kinderen in kapotte kleding rondlopen en wil graag helpen.',
      'Met jouw gift krijgt een kind een set stevige kleren voor dagelijks gebruik. Daarin kan het naar school, buiten spelen en bij koeler weer warm blijven.',
    ],
  },
  {
    id: 'congo-schoolontbijt', land: 'Congo', projectcode: 'FR132', bedrag: '20',
    titel: 'Een dag schoolontbijt', naam: 'Schoolontbijt Congo',
    tekst: 'Een dag ontbijt voor de hele school: met een volle maag leer je beter.',
    verhaal: [
      'Voor kinderen op de Mozesschool in Kashongolere is thuis ontbijten niet vanzelfsprekend. Daarom zorgt het schoolteam voor ontbijt. Het helpt ondervoeding tegen te gaan en geeft kinderen energie om op te letten, vragen te stellen en mee te doen in de klas.',
      'Sinds 2015 biedt Action Uruma onderwijs in dit dorp. Vanwege de hoge mate van ondervoeding door armoede en gewapende conflicten is Action Uruma daarnaast ook gestart met het aanbieden van een schoolontbijt: een voedzame pap met veel plantaardige eiwitten. Kinderen in het dorp eten vaak maar één maaltijd per dag. Dit heeft invloed op de mate van concentratie en schoolprestaties. Door de dag te starten met een schoolontbijt bestrijdt Action Uruma ondervoeding en krijgen de kinderen kansen op betere schoolprestaties, wat direct invloed heeft op hun kansen in de toekomst. Kinderen die ondervoed zijn, hebben een grotere kans op ziektes en daarbij minder kracht om te herstellen. Met een schoolontbijt kun je dus letterlijk een kinderleven redden.',
      'Met jouw gift geef je de hele school één dag ontbijt. Een maaltijd vóór de les maakt een groot verschil voor een kind dat anders met een lege maag aan de schooldag begint.',
    ],
  },
].map((c) => ({ ...c, foto: `img/${c.id}.jpg`, periodiek: 'eenmalig' }));

// De algemene gift: de donateur kiest zelf het bedrag (#vrij-bedrag of
// #vrij-bedrag/<bedrag>). FR000 is "waar het meest nodig is", net als in het
// algemene donatieformulier op go.forerunner.nl.
export const VRIJ_BEDRAG = {
  id: 'vrij-bedrag', vrij: true, projectcode: 'FR000', bedrag: null, periodiek: 'eenmalig',
  land: 'Algemene gift', titel: 'Vrij bedrag', kop: 'Waar mijn hulp het meest nodig is',
  naam: 'Waar mijn hulp het meest nodig is',
  verhaal: [
    'Met een algemene gift kies je niet één cadeau of project. Forerunner zet je gift in waar de nood op dat moment het grootst is, bij een van onze lokale samenwerkingspartners.',
    'Zo kunnen zij snel en praktisch helpen: met voedsel, onderwijs, zorg of Bijbels.',
  ],
};
