/*
  LIVE: het formulier op de detailpagina van de Geefshop. Lees
  docs/live/README.md voordat je iets wijzigt: dit formulier verstuurt echte
  donaties.

  Bij een cadeau liggen het cadeau en het bedrag vast: de donateur koos het
  cadeau in het overzicht. Er is geen winkelmandje. De projectcode en het
  bedrag volgen het cadeau (cadeaus.js). Bij een vrij bedrag (VRIJ_BEDRAG)
  kiest de donateur het bedrag hier, met de bedragkiezer uit bedrag.js; de
  projectcode is dan FR000, "waar het meest nodig is".

  De pagina heeft <form id="donatie"> met daarin <div id="formulier-cadeau">
  (naam en bedrag van het cadeau) en <div id="formulier-velden">; deze module
  vult die.

  De backend (POST /donate):
  - bedrag: '35', '250' of een vrij bedrag als '12.50'. Minimaal 5.
  - periodiek: 'once'; de winkel heeft alleen eenmalige cadeaus.
  - projectcode: die van het cadeau.

  Testmodus: open de pagina met ?test. De pagina verstuurt dan niets en toont
  wat ze zou sturen.
*/
import { bedragTekst } from './opmaak.js';
import { bedragKiezerHtml, startBedragKiezer, MINIMUM, STANDAARD } from './bedrag.js';

const DONATIE_URL = 'https://forerunner-info.appspot.com/donate';
const TESTMODUS = new URLSearchParams(location.search).has('test');

const FOUTMELDINGEN = {
  bedrag: `Kies een bedrag, of vul een bedrag in van minimaal € ${MINIMUM}.`,
  naam: 'Vul je voor- en achternaam in.',
  email: 'Vul een geldig e-mailadres in.',
};

const VELDEN_HTML = `
    <div class="velden">
      <div>
        <label class="veldnaam" for="naam">Voor- en achternaam</label>
        <input type="text" name="name" id="naam" autocomplete="name" required>
        <p class="fout" id="fout-naam" aria-live="polite"></p>
      </div>
      <div>
        <label class="veldnaam" for="email">E-mailadres</label>
        <input type="email" name="email" id="email" autocomplete="email" inputmode="email" required>
        <p class="fout" id="fout-email" aria-live="polite"></p>
      </div>
    </div>
    <div class="afronden">
      <label class="nieuwsbrief"><input type="checkbox" name="newsletter" value="YES">Houd me via de nieuwsbrief op de hoogte van Forerunner.</label>
      <button class="geef" type="submit" id="geef">Verder naar betalen</button>
    </div>
    <ul class="vertrouwen">
      <li>Je betaalt veilig via Mollie, met iDEAL of creditcard.</li>
      <li>Forerunner is een ANBI: je gift is aftrekbaar.</li>
    </ul>`;

const TESTMELDING_HTML = `
    <dialog id="testmelding">
      <h2>Testmodus</h2>
      <p>De pagina verstuurt niets, omdat het adres ?test bevat. Dit zou naar de backend gaan:</p>
      <pre id="testmelding-data"></pre>
      <form method="dialog"><button>Sluiten</button></form>
    </dialog>`;

// Het eerste veld met een fout ('bedrag', 'naam' of 'email'), of null.
export function eersteFout({ bedrag, naam, emailGeldig }) {
  if (!bedrag) return 'bedrag';
  if (!naam) return 'naam';
  if (!emailGeldig) return 'email';
  return null;
}

// Het formulier post naar de backend, in het hele venster: Mollie mag niet in
// de iframe openen.
function zetVerzending(form) {
  form.method = 'post';
  form.action = DONATIE_URL;
  form.target = '_top';
  form.noValidate = true;
  form.insertAdjacentHTML('afterbegin', `
      <input type="hidden" name="currency" value="EUR">
      <input type="hidden" name="projectcode" value="">
      <input type="hidden" name="periodiek" value="once">
      <input type="hidden" name="bedrag" value="">`);
}

// Start het formulier. Geeft de functie terug die het gekozen cadeau zet.
export function startFormulier(form) {
  zetVerzending(form);
  form.querySelector('#formulier-velden').insertAdjacentHTML('beforeend', VELDEN_HTML);
  if (TESTMODUS) document.body.insertAdjacentHTML('beforeend', TESTMELDING_HTML);

  const naam = form.querySelector('#naam');
  const email = form.querySelector('#email');
  const knop = form.querySelector('#geef');
  const fout = { naam: form.querySelector('#fout-naam'), email: form.querySelector('#fout-email') };
  const plekCadeau = form.querySelector('#formulier-cadeau');
  let cadeau = null;
  let kiezer = null; // alleen bij een vrij bedrag
  const bedrag = () => (cadeau.vrij ? kiezer.bedrag : cadeau.bedrag);

  function wisFouten() {
    for (const melding of Object.values(fout)) melding.textContent = '';
    naam.removeAttribute('aria-invalid');
    email.removeAttribute('aria-invalid');
  }

  function toonFout(veld) {
    if (veld === 'bedrag') {
      fout.bedrag.textContent = FOUTMELDINGEN.bedrag;
      kiezer.focus();
      kiezer.el.scrollIntoView({ behavior: 'smooth', block: 'center' });
      return;
    }
    const invoer = { naam, email }[veld];
    fout[veld].textContent = FOUTMELDINGEN[veld];
    invoer.setAttribute('aria-invalid', 'true');
    invoer.focus({ preventScroll: true });
    invoer.scrollIntoView({ behavior: 'smooth', block: 'center' });
  }

  function toonTestmelding() {
    const data = new FormData(form);
    document.getElementById('testmelding-data').textContent =
      `${cadeau.vrij ? 'Vrij bedrag' : 'Cadeau'}: ${cadeau.naam} (${cadeau.periodiek})\n\n` +
      `POST ${form.action}\n\n` +
      [...data].map(([k, v]) => `${k} = ${v}`).join('\n');
    document.getElementById('testmelding').showModal();
  }

  // Na het versturen: een tweede klik mag geen tweede betaling starten.
  function blokkeer() {
    setTimeout(() => {
      knop.disabled = true;
      knop.textContent = 'Even geduld…';
    });
  }

  // Na 'terug' uit Mollie staat de pagina soms nog in de cache. Zet alles weer aan.
  function herstel() {
    knop.disabled = false;
    knop.textContent = 'Verder naar betalen';
  }

  form.addEventListener('submit', (e) => {
    wisFouten();
    naam.value = naam.value.trim();
    const veld = cadeau && eersteFout({ bedrag: bedrag(), naam: naam.value, emailGeldig: email.value !== '' && email.checkValidity() });
    if (veld || !cadeau) {
      e.preventDefault();
      if (veld) toonFout(veld);
      return;
    }
    form.elements.projectcode.value = cadeau.projectcode;
    form.elements.periodiek.value = 'once';
    form.elements.bedrag.value = bedrag();
    if (TESTMODUS) {
      e.preventDefault();
      toonTestmelding();
      return;
    }
    blokkeer();
  });

  // Typen in een veld met een fout haalt de fout weg.
  for (const [sleutel, veld] of Object.entries({ naam, email })) {
    veld.addEventListener('input', () => {
      fout[sleutel].textContent = '';
      veld.removeAttribute('aria-invalid');
    });
  }

  // Enter in een tekstveld verstuurt het formulier niet meteen.
  for (const veld of [naam, email]) {
    veld.addEventListener('keydown', (e) => {
      if (e.key === 'Enter') { e.preventDefault(); veld.blur(); }
    });
  }

  window.addEventListener('pageshow', herstel);

  return function kiesCadeau(gekozen) {
    cadeau = gekozen;
    herstel();
    form.querySelector('.geen-mandje').hidden = Boolean(cadeau.vrij);
    form.querySelector('h2').textContent = cadeau.vrij ? 'Geef een vrij bedrag' : 'Geef dit cadeau';
    if (cadeau.vrij) {
      plekCadeau.classList.add('vrij');
      plekCadeau.innerHTML = `
      ${bedragKiezerHtml('vrij')}
      <p class="fout" id="fout-bedrag" aria-live="polite"></p>`;
      fout.bedrag = plekCadeau.querySelector('#fout-bedrag');
      kiezer = startBedragKiezer(plekCadeau.querySelector('.bedrag-kiezer'), () => { fout.bedrag.textContent = ''; });
      kiezer.zet(cadeau.bedrag || STANDAARD);
    } else {
      plekCadeau.classList.remove('vrij');
      plekCadeau.innerHTML = `
      <span class="naam">${cadeau.naam}</span>
      <span class="bedrag"><span>Bedrag</span> € ${bedragTekst(cadeau.bedrag)}</span>`;
      delete fout.bedrag;
      kiezer = null;
    }
    wisFouten();
  };
}
