// Headless live checks of www.forerunner.nl/geefshop. Read only.
const { launchHeadless } = require('./lib/headless.js');
const b = await launchHeadless(); const out = [];
const open = async (q, w) => { const p = await b.newPage({ viewport: { width: w, height: 900 }, isMobile: w < 800, userAgent: cfg.userAgent });
  await p.goto(cfg.site + '/geefshop' + q, { waitUntil: 'load' }); await p.waitForTimeout(7000); return p; };
const fr = p => p.frames().find(f => f.url().startsWith('https://go.forerunner.nl/actie/geefshop/'));
const info = async p => { const f = fr(p); return { url: p.url().replace(cfg.site, ''), src: f && f.url().replace('https://go.forerunner.nl', ''), h: await p.evaluate(() => Math.round(document.getElementById('geefshop').getBoundingClientRect().height)), inner: f && await f.evaluate(() => document.documentElement.scrollHeight),
  view: f && await f.evaluate(() => { const v = [...document.querySelectorAll('h1,h2,.melding,[role=alert]')].filter(e => e.offsetParent).map(e => e.textContent.trim().slice(0, 60)); return v.slice(0, 4).join(' / '); }) }; };
// 1. lazy images: scroll through, then count loaded images
for (const w of [1280, 390]) { const p = await open('', w);
  const H = await p.evaluate(() => document.body.scrollHeight); for (let y = 0; y < H; y += 600) { await p.evaluate(y => scrollTo(0, y), y); await p.waitForTimeout(250); } await p.waitForTimeout(2000);
  const im = await fr(p).evaluate(() => { const a = [...document.querySelectorAll('img')].filter(i => i.offsetParent); return a.filter(i => i.complete && i.naturalWidth > 0).length + '/' + a.length; });
  await p.evaluate(() => scrollTo(0, 0)); await p.screenshot({ path: cfg.out(`geefshop-scrolled-${w}.png`), fullPage: true });
  out.push(`images loaded after scroll @${w}: ${im}`); await p.close(); }
// 2. deep links and return states
for (const q of ['?land=india', '?cadeau=kosovo-hout', '?test&donatie=betaald', '?test&fout=email', '?donatie=mislukt']) { const p = await open(q, 1280);
  out.push(`${q}: ` + JSON.stringify(await info(p))); await p.screenshot({ path: cfg.out(`geefshop-${q.replace(/\W+/g, '-')}.png`) }); await p.close(); await new Promise(r => setTimeout(r, 1000)); }
// 3. click a gift in the overview: address bar follows, back button
{ const p = await open('', 1280); const f = fr(p);
  await f.locator('a[href^="#cadeau/"]').first().click(); await p.waitForTimeout(2500); out.push('after click gift: ' + JSON.stringify(await info(p)));
  await f.locator('a[href^="#land/"], a[href="#"], a[href^="#alle"]').first().click().catch(e => out.push('no country link: ' + e.message.split('\n')[0])); await p.waitForTimeout(2500); out.push('after click tab: ' + JSON.stringify(await info(p)));
  await p.goBack().catch(() => {}); await p.waitForTimeout(2500); out.push('after back: ' + JSON.stringify(await info(p))); await p.close(); }
await b.close(); return out.join('\n');
