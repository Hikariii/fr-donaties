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
      'In de bergdorpen van India hebben Grace Mission en haar partners honderden kleine gemeenten gesticht onder de Kuvi-stam.',
      'Met jouw gift krijgen jonge kerken vijf Bijbels en vijf liedboeken. Zo kunnen gelovigen samen lezen en zingen, ook in dorpen ver van de stad.',
    ],
  },
  {
    id: 'paraguay-huisje', land: 'Paraguay', projectcode: 'FR430', bedrag: '250',
    titel: 'Een huisje opknappen', naam: 'Huisje opknappen Paraguay',
    tekst: 'Help een gezin hun woonplek te verbeteren.',
    verhaal: [
      'In de arme wijken van Ciudad del Este wonen gezinnen in kleine houten huisjes. Als het regent, wordt binnen alles nat.',
      'Met jouw gift helpt het team van Gebed & Zending een gezin hun woonplek te verbeteren. Dit jaar kon het team voor één gezin zelfs een stenen huis bouwen.',
    ],
  },
  {
    id: 'myanmar-noodhulp', land: 'Myanmar', projectcode: 'FR202', bedrag: '15',
    titel: 'Een noodhulppakket', naam: 'Noodhulppakket Myanmar',
    tekst: 'Drinkwater en eerste levensbehoeften bij nood.',
    verhaal: [
      'Door de burgeroorlog en de zware aardbeving zijn veel mensen in Myanmar in nood. David Lawma en zijn team vangen vluchtelingen op en delen voedsel, eerste levensbehoeften en medicijnen uit.',
      'Met jouw gift krijgt iemand in nood een noodhulppakket.',
    ],
  },
  {
    id: 'congo-geboortezorg', land: 'Congo', projectcode: 'FR132', bedrag: '100',
    titel: 'Zorg bij de geboorte', naam: 'Geboortezorg Congo',
    tekst: 'Een maand verpleegkundige zorg in de kliniek, voor moeders, baby\'s en iedereen die zorg nodig heeft.',
    verhaal: [
      'Meer dan 70% van de mensen in Congo heeft geen toegang tot medische zorg. In een sloppenwijk in Goma bouwt Action Uruma daarom de kliniek Uzima Tele. Uzima betekent "leven".',
      'De kliniek richt zich op zwangere vrouwen, bevallingen en zieke kinderen. Met jouw gift betaal je een maand verpleegkundige zorg.',
    ],
  },
  {
    id: 'kosovo-hout', land: 'Kosovo', projectcode: 'FR205', bedrag: '50',
    titel: 'Een kuub hout', naam: 'Een kuub hout Kosovo',
    tekst: 'Een kubieke meter hout: een warm huis voor een gezin in de winter.',
    verhaal: [
      'Kosovo is het armste land van Europa, en de winter is er voor arme gezinnen de zwaarste tijd. Metush en Nora in Gjakova delen daarom onder meer brandhout uit.',
      'Met jouw gift krijgt een gezin een kuub hout voor een warm huis in de winter.',
    ],
  },
  {
    id: 'paraguay-dokter', land: 'Paraguay', projectcode: 'FR430', bedrag: '50',
    titel: 'Bezoek aan dokter of tandarts', naam: 'Bezoek aan dokter of tandarts Paraguay',
    tekst: 'Zorg van een dokter of tandarts voor een kind dat het nodig heeft.',
    verhaal: [
      'Het team van Gebed & Zending bezoekt gezinnen in de arme wijken van Ciudad del Este en ziet wat ze nodig hebben, ook medische hulp.',
      'Met jouw gift kan een kind naar de dokter of de tandarts.',
    ],
  },
  {
    id: 'india-schoolgeld', land: 'India', projectcode: 'FR230', bedrag: '150',
    titel: 'Schoolgeld voor een heel jaar', naam: 'Schoolgeld voor een heel jaar India',
    tekst: 'Een kind uit Grace Home gaat een heel jaar naar school.',
    verhaal: [
      'Grace Home is een thuis voor kinderen uit extreme armoede in de bergen van India. In de afgelegen dorpen waar zij vandaan komen, zijn nauwelijks scholen.',
      'Met jouw gift gaat een kind een heel jaar naar school. Onderwijs is voor deze kinderen de weg uit de armoede.',
    ],
  },
  {
    id: 'myanmar-bijbels', land: 'Myanmar', projectcode: 'FR202', bedrag: '25',
    titel: 'Vijf Bijbels uitdelen', naam: 'Vijf Bijbels Myanmar',
    tekst: 'Help mensen om zelf Gods Woord te ontdekken.',
    verhaal: [
      'In Myanmar groeit de kerk, ondanks de burgeroorlog. David Lawma en zijn team delen Bijbels uit in hun netwerk van kleine kerken rond Taungoo. Omdat het in Myanmar illegaal is om Bijbels te verkopen, worden ze in Thailand gedrukt.',
      'Met jouw gift krijgen vijf mensen een eigen Bijbel.',
    ],
  },
  {
    id: 'congo-naaimachine', land: 'Congo', projectcode: 'FR132', bedrag: '150',
    titel: 'Een naaimachine', naam: 'Naaimachine Congo',
    tekst: 'Een naaimachine voor de naaitraining: een vak voor de toekomst.',
    verhaal: [
      'In Goma leren vrouwen zes maanden lang het naaivak bij Action Uruma. Velen van hen zijn door de oorlog gevlucht; een eigen inkomen is voor hen van levensbelang.',
      'De opleiding heeft maar elf lesmachines, en de vrouwen moeten hun oefentijd delen. Met jouw gift komt er een naaimachine bij.',
    ],
  },
  {
    id: 'kosovo-meel', land: 'Kosovo', projectcode: 'FR205', bedrag: '15',
    titel: 'Een zak meel', naam: 'Zak meel Kosovo',
    tekst: 'Meel om brood te bakken voor een gezin in een dorp bij Gjakova.',
    verhaal: [
      'Nora en Metush bezoeken met hun team regelmatig arme gezinnen in de dorpen rond Gjakova, met bijbelclubs en praktische hulp zoals voedsel.',
      'Met jouw gift is er meel om brood te bakken voor een gezin in zo\'n dorp.',
    ],
  },
  {
    id: 'paraguay-schoolgeld', land: 'Paraguay', projectcode: 'FR430', bedrag: '150',
    titel: 'Schoolgeld voor een jaar', naam: 'Schoolgeld voor een jaar Paraguay',
    tekst: 'Een kind gaat een heel jaar naar school, in plaats van te werken.',
    verhaal: [
      'In Paraguay moeten veel kinderen werken in plaats van naar school gaan, zodat het gezin kan rondkomen.',
      'Met jouw gift gaat een kind een heel jaar naar school, met schoolboeken en schoolspullen. Het kind blijft gewoon bij het eigen gezin wonen.',
    ],
  },
  {
    id: 'india-menstruatieset', land: 'India', projectcode: 'FR230', bedrag: '15',
    titel: 'Menstruatieset tienermeisje', naam: 'Menstruatieset tienermeisje India',
    tekst: 'Een tienermeisje kan elke dag naar school, ook als ze ongesteld is.',
    verhaal: [
      'Voor veel meisjes in de Indiase bergdorpen is een eigen menstruatieset niet vanzelfsprekend.',
      'Met jouw gift kan een tienermeisje elke dag naar school, ook als ze ongesteld is. Het team van Grace Mission geeft in de dorpen ook voorlichting over hygiëne en menstruatie.',
    ],
  },
  {
    id: 'paraguay-voedselpakket', land: 'Paraguay', projectcode: 'FR430', bedrag: '30',
    titel: 'Voedselpakket voor een gezin', kop: 'Geef een gezin een voedselpakket',
    naam: 'Voedselpakket Paraguay',
    tekst: 'Een voedselpakket geeft een gezin rust en houvast.',
    verhaal: [
      'Voor gezinnen die moeite hebben om rond te komen, is voldoende eten niet vanzelfsprekend. Met jouw cadeau ontvangt een gezin belangrijke levensmiddelen. Dat betekent niet alleen voedsel op tafel, maar ook wat minder zorgen voor ouders.',
      'Onze lokale partners kennen de gezinnen persoonlijk en zorgen ervoor dat praktische hulp op de juiste plek terechtkomt.',
    ],
    fotoGroot: 'img/paraguay-voedselpakket-groot.jpg',
  },
  {
    id: 'congo-schoolontbijt', land: 'Congo', projectcode: 'FR132', bedrag: '20',
    titel: 'Een dag schoolontbijt', naam: 'Schoolontbijt Congo',
    tekst: 'Een dag ontbijt voor de hele school: met een volle maag leer je beter.',
    verhaal: [
      'In een dorp in Zuid-Kivu gaan kinderen naar school die anders geen onderwijs zouden krijgen. Om ondervoeding tegen te gaan, krijgen ze op school ontbijt.',
      'Met jouw gift ontbijt de hele school een dag. Met een volle maag leer je beter.',
    ],
  },
  {
    id: 'india-kleding', land: 'India', projectcode: 'FR230', bedrag: '25',
    titel: 'Set nieuwe kleding voor een kind', naam: 'Set nieuwe kleding India',
    tekst: 'Nieuwe kleren voor een kind in Grace Home.',
    verhaal: [
      'In Grace Home wonen kinderen uit extreme armoede. Ze krijgen er een veilig thuis, drie maaltijden per dag en onderwijs.',
      'Met jouw gift krijgt een kind een set nieuwe kleding.',
    ],
  },
  {
    id: 'congo-beroepsonderwijs', land: 'Congo', projectcode: 'FR132', bedrag: '40',
    titel: 'Een maand beroepsonderwijs', naam: 'Een maand beroepsonderwijs Congo',
    tekst: 'Een maand beroepsonderwijs voor een kind op de middelbare school.',
    verhaal: [
      'Op de Mozesschool in Zuid-Kivu gaan 336 kinderen naar school. Voor de oudere leerlingen is er nu een derde leerjaar voortgezet onderwijs, met een docent die hen een vak in de bouw leert.',
      'Met jouw gift betaal je een maand beroepsonderwijs: een vak geeft een kind later kans op werk.',
    ],
  },
  {
    id: 'paraguay-kleding', land: 'Paraguay', projectcode: 'FR430', bedrag: '15',
    titel: 'Set kleding voor een kind', naam: 'Set kleding voor een kind Paraguay',
    tekst: 'Warme, nieuwe kleding voor een kind.',
    verhaal: [
      'Het team van Gebed & Zending in Ciudad del Este helpt kinderen en gezinnen in armoede. Dit jaar kregen twintig kinderen een schooluniform, boeken en een rugzak.',
      'Met jouw gift krijgt een kind warme, nieuwe kleding.',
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
