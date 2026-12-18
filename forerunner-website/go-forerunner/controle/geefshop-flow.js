// Donation flow test on www.forerunner.nl/geefshop with the iframe in ?test mode (nothing is sent). Read only.
const { launchHeadless } = require('./lib/headless.js');
const b = await launchHeadless(); const out = [];
const start = async (w) => { const p = await b.newPage({ viewport: { width: w, height: 900 }, isMobile: w < 800, userAgent: cfg.userAgent });
  await p.goto(cfg.site + '/geefshop', { waitUntil: 'load' }); await p.waitForTimeout(3000);
  await p.evaluate(() => { const f = document.getElementById('geefshop'); f.src = 'https://go.forerunner.nl/actie/geefshop/?test'; });
  await p.waitForTimeout(7000); return p; };
const fr = p => p.frames().find(f => f.url().startsWith('https://go.forerunner.nl/actie/geefshop/'));
const hgt = async p => ({ iframe: await p.evaluate(() => Math.round(document.getElementById('geefshop').getBoundingClientRect().height)), inner: await fr(p).evaluate(() => document.documentElement.scrollHeight), hash: fr(p).url().split('#')[1] || '', bar: p.url().replace(cfg.site, '') });
const fill = async (f) => { await f.locator('#naam').fill('Test Persoon'); await f.locator('#email').fill('test@example.org'); };
const submit = async (f) => { await f.locator('#geef').click(); await f.waitForTimeout(1200); };
const dlg = async (f) => f.evaluate(() => { const d = document.getElementById('testmelding'); return d && d.open ? document.getElementById('testmelding-data').textContent : null; });
const errs = async (f) => f.evaluate(() => [...document.querySelectorAll('.fout')].map(e => e.textContent.trim()).filter(Boolean).join(' | '));
for (const w of [1280, 390]) {
  // A. free amount from the overview ("Waar mijn hulp het meest nodig is")
  { const p = await start(w); const f = fr(p);
    const formAttr = await f.evaluate(() => { const x = document.querySelector('form'); return { action: x.action, target: x.target, method: x.method }; });
    const vrij = f.locator('input[inputmode="decimal"], input[placeholder*="minimaal"]').first();
    await vrij.fill('12,50'); await p.waitForTimeout(500);
    const knop = f.locator('a,button').filter({ hasText: /^Geef €/ }).first(); out.push(`@${w} A overview button: "${(await knop.textContent()).trim()}"`);
    await knop.click(); await p.waitForTimeout(2500); out.push(`@${w} A after choose: ` + JSON.stringify(await hgt(p)));
    await submit(f); out.push(`@${w} A empty submit errors: ${await errs(f)} | dialog=${!!(await dlg(f))}`);
    await fill(f); await submit(f); out.push(`@${w} A test dialog:\n` + (await dlg(f)) + `\n  form=${JSON.stringify(formAttr)}`);
    await p.screenshot({ path: cfg.out(`flow-vrij-${w}.png`) }); await p.close(); }
  // A2. too low amount
  { const p = await start(w); const f = fr(p);
    await f.locator('input[inputmode="decimal"], input[placeholder*="minimaal"]').first().fill('3'); await p.waitForTimeout(400);
    await f.locator('a,button').filter({ hasText: /^Geef/ }).first().click(); await p.waitForTimeout(2000);
    await fill(f); await submit(f); out.push(`@${w} A2 amount 3: errors="${await errs(f)}" dialog=${!!(await dlg(f))} ` + JSON.stringify(await hgt(p))); await p.close(); }
  // B. a gift
  { const p = await start(w); const f = fr(p);
    const g = f.locator('a[href^="#cadeau/"]').first(); out.push(`@${w} B gift link: ${await g.getAttribute('href')}`);
    await g.click(); await p.waitForTimeout(2500); out.push(`@${w} B after choose: ` + JSON.stringify(await hgt(p)));
    await fill(f); await submit(f); out.push(`@${w} B test dialog:\n` + (await dlg(f)));
    await p.screenshot({ path: cfg.out(`flow-cadeau-${w}.png`) }); await p.close(); }
}
await b.close(); return out.join('\n');
