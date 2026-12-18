// Run one step file in the browser started by start.sh.
//
//   node run.js <step.js>                    first tab whose URL contains "/config" (the admin)
//   node run.js <step.js> --tab <text>       first tab whose URL contains <text>
//   node run.js <step.js> --window <label>   own window per label (sq, gsc, bing, ahrefs, ...), created on first use
//
// A step file is the BODY of an async function with these parameters:
//   page     Playwright Page of the chosen tab or window
//   ctx      the BrowserContext (for ctx.newPage() and the like)
//   fs       node:fs
//   require  resolves relative to this folder (e.g. require('./lib/headless.js'))
//   L        Squarespace editor helpers (lib/editor.js) bound to page
//   cfg      config.js (cfg.out('shot.png') = path in the work dir, cfg.admin, cfg.site, ...)
//   env      process.env
// Whatever the step returns is printed. A step that refuses to act returns a string starting with ABORT or REFUSED.
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright-core');
const cfg = require('./config.js');

function args() {
  const a = process.argv.slice(2);
  const o = { step: a[0], tab: '/config', window: null };
  for (let i = 1; i < a.length; i++) {
    if (a[i] === '--tab') o.tab = a[++i];
    else if (a[i] === '--window') o.window = a[++i];
    else o.tab = a[i]; // backwards compatible: second positional = tab text
  }
  return o;
}

async function targetId(ctx, p) {
  const s = await ctx.newCDPSession(p);
  const { targetInfo } = await s.send('Target.getTargetInfo');
  await s.detach();
  return targetInfo.targetId;
}

async function windowPage(browser, ctx, label) {
  const dir = cfg.out('windows');
  fs.mkdirSync(dir, { recursive: true });
  const file = path.join(dir, label + '.target');
  if (fs.existsSync(file)) {
    const want = fs.readFileSync(file, 'utf8').trim();
    for (const p of ctx.pages()) if ((await targetId(ctx, p).catch(() => null)) === want) return p;
  }
  const bs = await browser.newBrowserCDPSession();
  const { targetId: id } = await bs.send('Target.createTarget', { url: 'about:blank', newWindow: true, background: true });
  for (let i = 0; i < 50; i++) {
    for (const p of ctx.pages()) if ((await targetId(ctx, p).catch(() => null)) === id) { fs.writeFileSync(file, id); return p; }
    await new Promise((r) => setTimeout(r, 300));
  }
  return null;
}

(async () => {
  const o = args();
  if (!o.step) { console.error('usage: node run.js <step.js> [--tab <text> | --window <label>]'); process.exit(2); }
  const stepFile = path.resolve(o.step);
  const browser = await chromium.connectOverCDP(cfg.cdp).catch((e) => {
    console.error('No browser on ' + cfg.cdp + '. Start it with browser/start.sh. (' + e.message.split('\n')[0] + ')');
    process.exit(2);
  });
  const ctx = browser.contexts()[0];
  const page = o.window ? await windowPage(browser, ctx, o.window) : ctx.pages().find((p) => p.url().includes(o.tab));
  if (!page) { console.error(o.window ? 'could not open window ' + o.window : 'no tab with URL containing ' + o.tab); process.exit(2); }
  let L;
  const lazyL = new Proxy({}, { get: (_, k) => { L = L || require('./lib/editor.js')(page, cfg); return L[k]; } });
  try {
    const body = fs.readFileSync(stepFile, 'utf8');
    const AsyncFunction = Object.getPrototypeOf(async function () {}).constructor;
    const fn = new AsyncFunction('page', 'ctx', 'fs', 'require', 'L', 'cfg', 'env', body);
    const r = await fn(page, ctx, fs, require, lazyL, cfg, process.env);
    if (r !== undefined) console.log(typeof r === 'string' ? r : JSON.stringify(r, null, 1));
    if (typeof r === 'string' && /^(ABORT|REFUSED)/.test(r)) process.exitCode = 3;
  } catch (e) {
    console.error('STEP ERROR:', e.message);
    process.exitCode = 1;
  } finally {
    await browser.close().catch(() => {}); // closes the CDP connection only, not the browser
  }
})();
