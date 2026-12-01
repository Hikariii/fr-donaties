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
    id: 'paraguay-voedselpakket', land: 'Paraguay', projectcode: 'FR430', bedrag: '35',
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
    id: 'congo-geboortezorg', land: 'Congo', projectcode: 'FR132', bedrag: null,
    titel: 'Zorg bij de geboorte', naam: 'Geboortezorg Congo',
    tekst: 'Help een moeder en baby met belangrijke geboortezorg.',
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
    id: 'congo-onderwijs', land: 'Congo', projectcode: 'FR132', bedrag: null,
    titel: 'Een jaar onderwijs', naam: 'Een jaar onderwijs Congo',
    tekst: 'Maak een jaar leren en groeien mogelijk.',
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
