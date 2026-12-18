// Public check of the go.forerunner.nl iframes on forerunner.nl pages. Read only, headless, no login.
//   SLUGS="doneer geef-hoop-grace-home" [WIDTHS="390 1280"] [QUERY="?maandelijks"] node browser/run.js go-forerunner/controle/iframes.js
// Per page and width: every iframe (id, title, src), its height after load, whether the form inside is taller
// than the iframe (cut off), and whether a vertical scrollbar would show. Screenshot: iframes-<slug>-<w>.png.
const { launchHeadless } = require('./lib/headless.js');
const b = await launchHeadless(); const out = [];
for (const s of env.SLUGS.split(' ')) for (const w of (env.WIDTHS || '390 1280').split(' ')) {
  const p = await b.newPage({ viewport: { width: +w, height: 900 }, isMobile: +w < 800, userAgent: cfg.userAgent });
  const r = await p.goto(cfg.site + '/' + s + (env.QUERY || ''), { waitUntil: 'load' });
  await p.waitForTimeout(7000); // the forms report their height after 0.5, 1.5, 3 and 6 s
  const frames = await p.evaluate(() => [...document.querySelectorAll('iframe')].filter(f => /forerunner|github\.io|appspot/.test(f.src)).map(f => ({
    id: f.id, title: f.title, src: f.src, h: Math.round(f.getBoundingClientRect().height), scrolling: f.getAttribute('scrolling') })));
  for (const f of frames) {
    const fr = p.frames().find(x => x.url() === f.src) || p.frames().find(x => x.url().split('?')[0] === f.src.split('?')[0]);
    f.inner = fr ? await fr.evaluate(() => Math.round(document.documentElement.scrollHeight)).catch(() => null) : null;
    f.cut = f.inner != null && f.inner > f.h + 4;
  }
  await p.screenshot({ path: cfg.out(`iframes-${s.replace(/\W+/g, '-')}-${w}.png`), fullPage: true });
  out.push(`## /${s}${env.QUERY || ''} ${w}px status ${r && r.status()}`, ...(frames.length ? frames.map(f => `  ${f.cut ? 'CUT ' : 'ok  '} #${f.id} h=${f.h} inner=${f.inner} title="${f.title}" ${f.src}`) : ['  no go.forerunner.nl iframe']));
  await p.close(); await new Promise(r => setTimeout(r, 1000));
}
await b.close(); return out.join('\n');
