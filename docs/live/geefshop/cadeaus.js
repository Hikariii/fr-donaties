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

export const CADEAUS = [
  {
    id: 'india-schoolstart', land: 'India', projectcode: 'FR230', bedrag: '50',
    titel: 'Een goede schoolstart', naam: 'Schoolstart India',
    tekst: 'Uniform, tas en schoolboeken: samen klaar om te leren.',
  },
  {
    id: 'paraguay-voedselpakket', land: 'Paraguay', projectcode: 'FR430', bedrag: '30',
    titel: 'Een volle voorraadkast', kop: 'Geef een gezin een volle voorraadkast',
    naam: 'Voedselpakket Paraguay',
    tekst: 'Een voedselpakket geeft een gezin rust en houvast.',
    verhaal: [
      'Voor gezinnen die moeite hebben om rond te komen, is voldoende eten niet vanzelfsprekend. Met jouw cadeau ontvangt een gezin belangrijke levensmiddelen. Dat betekent niet alleen voedsel op tafel, maar ook wat minder zorgen voor ouders.',
      'Onze lokale partners kennen de gezinnen persoonlijk en zorgen ervoor dat praktische hulp op de juiste plek terechtkomt.',
    ],
    fotoGroot: 'img/paraguay-voedselpakket-groot.jpg',
  },
  {
    id: 'congo-geboortezorg', land: 'Congo', projectcode: 'FR132', bedrag: '100',
    titel: 'Zorg bij de geboorte', naam: 'Geboortezorg Congo',
    tekst: 'Een maand verpleegkundige zorg in de kliniek, voor moeders, baby\'s en iedereen die zorg nodig heeft.',
  },
  {
    id: 'myanmar-bijbels', land: 'Myanmar', projectcode: 'FR202', bedrag: '20',
    titel: 'Vijf Bijbels uitdelen', naam: 'Vijf Bijbels Myanmar',
    tekst: 'Help mensen om zelf Gods Woord te ontdekken.',
  },
  {
    id: 'india-bijbels-liedboeken', land: 'India', projectcode: 'FR201', bedrag: null,
    titel: 'Bijbels en liedboeken', naam: 'Bijbels en liedboeken India',
    tekst: 'Steun jonge kerken met materiaal voor geloof en zang.',
  },
  {
    id: 'myanmar-noodhulp', land: 'Myanmar', projectcode: 'FR202', bedrag: '15',
    titel: 'Een noodhulppakket', naam: 'Noodhulppakket Myanmar',
    tekst: 'Drinkwater en eerste levensbehoeften bij nood.',
  },
  {
    id: 'paraguay-huisje', land: 'Paraguay', projectcode: 'FR430', bedrag: '250',
    titel: 'Een huisje opknappen', naam: 'Huisje opknappen Paraguay',
    tekst: 'Help een gezin hun woonplek te verbeteren.',
  },
  {
    id: 'india-schoolgeld', land: 'India', projectcode: 'FR230', bedrag: '150',
    titel: 'Schoolgeld voor een heel jaar', naam: 'Schoolgeld voor een heel jaar India',
    tekst: 'Een kind uit Grace Home gaat een heel jaar naar school.',
  },
  {
    id: 'paraguay-schoolgeld', land: 'Paraguay', projectcode: 'FR430', bedrag: '150',
    titel: 'Schoolgeld voor een jaar', naam: 'Schoolgeld voor een jaar Paraguay',
    tekst: 'Een kind gaat een heel jaar naar school, in plaats van te werken.',
  },
  {
    id: 'india-kleding', land: 'India', projectcode: 'FR230', bedrag: '25',
    titel: 'Set nieuwe kleding voor een kind', naam: 'Set nieuwe kleding India',
    tekst: 'Nieuwe kleren voor een kind in Grace Home.',
  },
  {
    id: 'paraguay-dokter', land: 'Paraguay', projectcode: 'FR430', bedrag: '50',
    titel: 'Bezoek aan dokter of tandarts', naam: 'Bezoek aan dokter of tandarts Paraguay',
    tekst: 'Zorg van een dokter of tandarts voor een kind dat het nodig heeft.',
  },
  {
    id: 'india-menstruatieset', land: 'India', projectcode: 'FR230', bedrag: '15',
    titel: 'Menstruatieset tienermeisje', naam: 'Menstruatieset tienermeisje India',
    tekst: 'Een tienermeisje kan elke dag naar school, ook als ze ongesteld is.',
  },
  {
    id: 'paraguay-kleding', land: 'Paraguay', projectcode: 'FR430', bedrag: '15',
    titel: 'Set kleding voor een kind', naam: 'Set kleding voor een kind Paraguay',
    tekst: 'Warme, nieuwe kleding voor een kind.',
  },
  {
    id: 'congo-schoolontbijt', land: 'Congo', projectcode: 'FR132', bedrag: '20',
    titel: 'Een dag schoolontbijt', naam: 'Schoolontbijt Congo',
    tekst: 'Een dag ontbijt voor de hele school: met een volle maag leer je beter.',
  },
  {
    id: 'kosovo-meel', land: 'Kosovo', projectcode: 'FR205', bedrag: '15',
    titel: 'Een zak meel', naam: 'Zak meel Kosovo',
    tekst: 'Meel om brood te bakken voor een gezin in een dorp bij Gjakova.',
  },
  {
    id: 'congo-naaimachine', land: 'Congo', projectcode: 'FR132', bedrag: '150',
    titel: 'Een naaimachine', naam: 'Naaimachine Congo',
    tekst: 'Een naaimachine voor de naaitraining: een vak voor de toekomst.',
  },
  {
    id: 'kosovo-hout', land: 'Kosovo', projectcode: 'FR205', bedrag: '50',
    titel: 'Een kuub hout', naam: 'Een kuub hout Kosovo',
    tekst: 'Een kubieke meter hout: een warm huis voor een gezin in de winter.',
  },
  {
    id: 'congo-beroepsonderwijs', land: 'Congo', projectcode: 'FR132', bedrag: '40',
    titel: 'Een maand beroepsonderwijs', naam: 'Een maand beroepsonderwijs Congo',
    tekst: 'Een maand beroepsonderwijs voor een kind op de middelbare school.',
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
