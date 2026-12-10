// LIVE: het overzicht en de detailpagina van de Geefshop. Lees docs/live/README.md.
//
// Eén pagina met twee weergaven, gekozen met het adres na de #:
//   (leeg)            alle cadeaus
//   #land/<land>      de cadeaus van één land ('#land/paraguay')
//   #cadeau/<id>      de detailpagina van één cadeau, met het formulier
//   #vrij-bedrag      de betaalpagina voor een algemene gift met een vrij
//                     bedrag; #vrij-bedrag/50 start met € 50
// Zo werkt de winkel in een iframe en later los op go.forerunner.nl.
import { bedragTekst } from './opmaak.js';
import { bedragKiezerHtml, startBedragKiezer, leesBedrag, STANDAARD } from './bedrag.js';

const TESTMODUS = new URLSearchParams(location.search).has('test');
const slug = (tekst) => tekst.toLowerCase();

const prijsHtml = (c) => (c.bedrag ? `€ ${bedragTekst(c.bedrag)}` : 'Bedrag volgt');

// Een kaart is een link naar de detailpagina. Zonder bedrag: geen link. De
// klasse land-<land> geeft de kaart de rand van haar land (gedeeld.css).
function kaartHtml(c) {
  const binnen = `
        <img src="${c.foto}" alt="" loading="lazy" draggable="false">
        <span class="inhoud">
          <span class="land">${c.land}</span>
          <span class="titel">${c.titel}</span>
          <span class="tekst">${c.tekst}</span>
          <span class="knop"><span>Geef dit cadeau</span><span class="prijs">${prijsHtml(c)}</span></span>
        </span>`;
  return c.bedrag
    ? `<a class="cadeau land-${slug(c.land)}" href="#cadeau/${c.id}" draggable="false">${binnen}</a>`
    : `<div class="cadeau volgt land-${slug(c.land)}" aria-disabled="true">${binnen}</div>`;
}

// Bovenaan de detailpagina: terug naar alle cadeaus of naar het land.
const kruimelHtml = (c) => `
      <a href="#">Alle cadeaus</a><span aria-hidden="true">/</span>${c.vrij ? '' : `
      <a href="#land/${slug(c.land)}">${c.land}</a><span aria-hidden="true">/</span>`}
      <span aria-current="page">${c.titel}</span>`;

const fotoHtml = (c) => (c.fotoGroot || c.foto
  ? `<img class="${c.fotoGroot ? 'staand' : 'liggend'}" src="${c.fotoGroot || c.foto}" alt="">`
  : '');

const verhaalHtml = (c) => `
      ${fotoHtml(c)}
      <div class="tekst">
        <p class="land">${c.land}</p>
        <h1 tabindex="-1">${c.kop || c.titel}</h1>
        ${(c.verhaal || [c.tekst]).map((p) => `<p>${p}</p>`).join('')}
      </div>`;

// Het filter: alle cadeaus, en elk land met een cadeau in de winkel.
function filterHtml(landen, actief) {
  const knop = (href, tekst, aan) =>
    `<a href="${href}"${aan ? ' aria-current="page"' : ''}>${tekst}</a>`;
  return knop('#', 'Alle cadeaus', !actief) +
    landen.map((l) => knop(`#land/${slug(l)}`, l, actief === slug(l))).join('');
}

// De balk van de algemene gift: een bedragkiezer, met € 25 al gekozen. De
// knop ernaast neemt het gekozen bedrag mee naar de betaalpagina.
function startAlgemeen(overzicht) {
  const plek = overzicht.querySelector('#algemeen-bedrag');
  const knop = overzicht.querySelector('#naar-vrij-bedrag');
  plek.innerHTML = bedragKiezerHtml('algemeen');
  const kiezer = startBedragKiezer(plek.firstElementChild, (bedrag) => {
    knop.href = bedrag ? `#vrij-bedrag/${bedrag}` : '#vrij-bedrag';
    knop.firstChild.textContent = bedrag ? `Geef € ${bedragTekst(bedrag)} ` : 'Geef een vrij bedrag ';
  });
  kiezer.zet(STANDAARD);
}

export function startWinkel({ cadeaus, vrijBedrag, overzicht, detail, toonCadeau }) {
  const inWinkel = TESTMODUS ? cadeaus : cadeaus.filter((c) => c.bedrag);
  const landen = [...new Set(inWinkel.map((c) => c.land))];
  const filter = overzicht.querySelector('.landen');
  const lijst = overzicht.querySelector('.cadeaus');
  let vorige = null;

  function toon() {
    const [soort, waarde] = decodeURIComponent(location.hash.slice(1)).split('/');
    const cadeau = soort === 'vrij-bedrag'
      ? { ...vrijBedrag, bedrag: leesBedrag(waarde) }
      : soort === 'cadeau' && cadeaus.find((c) => c.id === waarde && c.bedrag);
    const weergave = cadeau ? 'detail' : 'overzicht';

    if (cadeau) {
      detail.querySelector('.kruimel').innerHTML = kruimelHtml(cadeau);
      detail.querySelector('.verhaal').innerHTML = verhaalHtml(cadeau);
      detail.querySelector('.verhaal').classList.toggle('zonder-foto', !fotoHtml(cadeau));
      toonCadeau(cadeau);
    } else {
      const land = soort === 'land' && landen.some((l) => slug(l) === waarde) ? waarde : null;
      filter.innerHTML = filterHtml(landen, land);
      // Alle cadeaus: de volgorde van cadeaus.js. Eén land: het hoogste bedrag eerst.
      const getoond = land
        ? inWinkel.filter((c) => slug(c.land) === land).sort((a, b) => (Number(b.bedrag) || 0) - (Number(a.bedrag) || 0))
        : inWinkel;
      lijst.innerHTML = getoond.map(kaartHtml).join('');
    }
    overzicht.hidden = weergave !== 'overzicht';
    detail.hidden = weergave !== 'detail';

    // Naar boven bij een andere weergave; niet bij een ander filter.
    if (vorige && vorige !== weergave) {
      document.querySelector('.pagina').scrollIntoView({ block: 'start' });
      if (cadeau) detail.querySelector('h1').focus({ preventScroll: true });
    }
    vorige = weergave;
  }

  startAlgemeen(overzicht);
  window.addEventListener('hashchange', toon);
  kiesOokNaSlepen(lijst);
  toon();
}

// Indrukken en loslaten op dezelfde kaart opent die, ook als de muis
// tussendoor bewoog. Firefox (en Waterfox) geeft dan soms geen klik.
function kiesOokNaSlepen(lijst) {
  const KAART = 'a.cadeau';
  let begin = null;
  let netGekozen = false;

  lijst.addEventListener('pointerdown', (e) => {
    begin = e.button === 0 ? e.target.closest(KAART) : null;
  });
  lijst.addEventListener('pointerup', (e) => {
    const doel = e.target.closest(KAART);
    const zelfde = begin && doel === begin;
    begin = null;
    if (!zelfde || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
    netGekozen = true;
    setTimeout(() => { netGekozen = false; });
    location.hash = doel.getAttribute('href');
  });
  lijst.addEventListener('pointercancel', () => { begin = null; });
  // De klik die de browser eventueel nog stuurt, is dan al afgehandeld.
  lijst.addEventListener('click', (e) => {
    if (netGekozen && e.target.closest(KAART)) e.preventDefault();
  }, true);
}
