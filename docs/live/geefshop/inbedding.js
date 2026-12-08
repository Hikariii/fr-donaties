// LIVE: meldt de hoogte en het adres van de Geefshop aan de pagina eromheen. Lees docs/live/README.md.

// Meld de hoogte van de pagina aan de pagina eromheen, zodat die de iframe even
// hoog maakt en er geen schuifbalk in de iframe komt. Het script in het Code
// Block op forerunner.nl luistert naar dit bericht.
export function meldHoogteAanOuder() {
  if (window.parent === window) return;
  const meld = () => window.parent.postMessage(
    { type: 'forerunner-actie-hoogte', hoogte: document.body.getBoundingClientRect().height }, '*');
  new ResizeObserver(meld).observe(document.body);
  // Het script van de pagina eromheen luistert soms pas als deze pagina al
  // geladen is; de eerste melding gaat dan verloren. Meld daarom ook na het
  // laden en daarna nog een paar keer, zodat de iframe altijd de goede hoogte
  // krijgt.
  window.addEventListener('load', meld);
  for (const ms of [500, 1500, 3000, 6000]) setTimeout(meld, ms);
}

// Meld het adres na de # (het filter of het cadeau) aan de pagina eromheen. Het
// script in het Code Block zet het dan in het adres van forerunner.nl
// (?land=india, ?cadeau=<id>), zodat elk land en elk cadeau een eigen adres
// heeft dat je kunt delen.
export function meldAdresAanOuder() {
  if (window.parent === window) return;
  const meld = () => window.parent.postMessage(
    { type: 'forerunner-geefshop-adres', adres: location.hash }, '*');
  window.addEventListener('hashchange', meld);
  meld();
}
