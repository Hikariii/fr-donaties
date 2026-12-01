// LIVE: de bedragkiezer van de Geefshop, voor een vrij bedrag. Lees docs/live/README.md.
//
// Knoppen met vaste bedragen en een veld voor een ander bedrag. De knoppen en
// het veld hebben geen name, dus ze gaan niet mee naar de backend: het gekozen
// bedrag zet formulier.js in het verborgen veld 'bedrag'.
import { bedragTekst } from './opmaak.js';

export const SNELLE_BEDRAGEN = ['25', '50', '100'];
export const MINIMUM = 5;
export const STANDAARD = '25'; // al gekozen als er nog geen bedrag is

// '40' -> '40'; '12,5' -> '12.50'; '€ 7,25' -> '7.25'; '3', 'abc', '' -> null
export function leesBedrag(tekst) {
  const t = String(tekst ?? '').trim().replace(/^€\s*/, '').replace(',', '.');
  if (!/^\d+(\.\d{1,2})?$/.test(t)) return null;
  const n = Number(t);
  if (n < MINIMUM) return null;
  return Number.isInteger(n) ? String(n) : n.toFixed(2);
}

export const bedragKiezerHtml = (id) => `
      <div class="bedrag-kiezer" role="group" aria-labelledby="${id}-label">
        <span class="kiezer-label" id="${id}-label">Kies een bedrag</span>
        <div class="snel">${SNELLE_BEDRAGEN.map((b) => `
          <button type="button" data-bedrag="${b}" aria-pressed="false">€ ${b}</button>`).join('')}
        </div>
        <label class="ander" for="${id}-ander">Ander bedrag</label>
        <span class="euro-veld">
          <span aria-hidden="true">€</span>
          <input id="${id}-ander" inputmode="decimal" autocomplete="off" placeholder="minimaal ${MINIMUM}">
        </span>
      </div>`;

// Start een kiezer. onWijzig(bedrag) krijgt het bedrag ('50', '12.50') of null.
export function startBedragKiezer(el, onWijzig) {
  const knoppen = [...el.querySelectorAll('[data-bedrag]')];
  const ander = el.querySelector('input');
  let bedrag = null;

  function kies(nieuw, knop = null) {
    bedrag = nieuw;
    for (const k of knoppen) k.setAttribute('aria-pressed', String(k === knop));
    onWijzig(bedrag);
  }

  for (const knop of knoppen) {
    knop.addEventListener('click', () => {
      ander.value = '';
      kies(knop.dataset.bedrag, knop);
    });
  }
  ander.addEventListener('input', () => kies(leesBedrag(ander.value)));
  // Enter in het veld verstuurt het formulier niet meteen.
  ander.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') { e.preventDefault(); ander.blur(); }
  });

  return {
    get bedrag() { return bedrag; },
    // Zet een bedrag van buitenaf, bijvoorbeeld uit het adres.
    zet(nieuw) {
      const knop = knoppen.find((k) => k.dataset.bedrag === nieuw) || null;
      ander.value = nieuw && !knop ? bedragTekst(nieuw) : '';
      kies(nieuw, knop);
    },
    focus() { (knoppen.find((k) => k.getAttribute('aria-pressed') === 'true') || knoppen[0]).focus({ preventScroll: true }); },
    get el() { return el; },
  };
}
