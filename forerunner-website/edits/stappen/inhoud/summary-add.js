// env SLUG, SI, TAG, N [COLLECTION=Posts] [DEBUG]: adds a Summary Block to section SI that shows the
// N newest items of COLLECTION with tag TAG, as a grid. Desktop view, editor open. Does not save.
// The block lands at the top of the section: place it afterwards with the arrow keys (move it before sizing it).
if (!L.fr().url().split(/[?#]/)[0].endsWith('/' + env.SLUG)) return 'ABORT wrong page';
const COL = env.COLLECTION || 'Posts', N = +env.N, log = [];
const shot = async () => page.screenshot({ path: cfg.out('shot.png'), scale: 'css' });
// click the visible panel element (main page, right half) whose text is exactly t; nth counts matches from the top
const at = (t) => page.evaluate((t) => [...document.querySelectorAll('*')].filter(e => e.children.length === 0 && e.textContent.trim() === t && e.getBoundingClientRect().width > 0 && e.getBoundingClientRect().left > 900 && getComputedStyle(e).visibility === 'visible').map(e => { const r = e.getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2, r: r.right }; }).sort((a, b) => a.y - b.y), t);
const click = async (t, nth = 0, dx = 0) => { const p = (await at(t))[nth]; if (!p) { await shot(); throw new Error('panel item not found: ' + t); } await page.mouse.click(p.x + dx, p.y); await L.sleep(1800); if (env.DEBUG) { await page.screenshot({ path: cfg.out('summary-' + (++step) + '.png'), scale: 'css' }); } return p; };
let step = 0;
// 1. palette: search "Summary" (it is below the fold of the palette)
const before = await L.fr().evaluate(() => [...document.querySelectorAll('.fe-block')].map(b => b.getAttribute('data-block-id')));
await L.selectSection(+env.SI);
await page.locator('button:visible', { hasText: /add block/i }).first().click({ timeout: 8000 }); await L.sleep(1500);
await page.keyboard.type('Summary'); await L.sleep(1200);
if (!(await L.clickText('Summary'))) { await shot(); return 'ABORT no Summary in palette'; }
await L.sleep(4000);
const id = (await L.newBlockId(before))[0]; if (!id) { await shot(); return 'ABORT no new block'; }
log.push('block ' + id);
// 2. content: collection and tag
await L.blockTool('Edit'); await L.sleep(800);
await click('Content'); // the panel opens on the tab used last
await click('Select a Page');
const row = (await at(COL))[0]; if (!row) { await shot(); return 'ABORT no collection ' + COL; }
const box = await page.evaluate((y) => { const c = [...document.querySelectorAll('input[type=checkbox],[role=checkbox]')].filter(e => { const r = e.getBoundingClientRect(); return r.width > 0 && Math.abs(r.top + r.height / 2 - y) < 15; }); if (!c.length) return null; const r = c[0].getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2 }; }, row.y);
await page.mouse.click(box ? box.x : 1342, row.y); await L.sleep(2500);
await click('Back');
await click('Filter Items');
const tagRow = (await at('Tag'))[0];
const cur = (await at('None')).find(p => Math.abs(p.y - tagRow.y) < 12); // the value on the Tag row opens its list
await page.mouse.click(cur ? cur.x : tagRow.x + 200, tagRow.y); await L.sleep(1800);
await click(env.TAG);
log.push('tag ' + ((await at(env.TAG)).length ? 'set' : 'NOT SET'));
// not Escape: that closes the whole panel. The first Back click may only close the tag list.
for (let k = 0; k < 3 && (await at('Back')).length; k++) await click('Back');
// 3. design: grid and number of items
await click('Design');
if (!(await at('Grid')).length) {
  for (const cur of ['Wall', 'Carousel', 'List']) if ((await at(cur)).length) { await click(cur); break; }
  await click('Grid');
}
const range = page.locator('input[type="range"]:visible').first();
await range.focus(); let v = +(await range.inputValue());
for (let k = 0; k < 40 && v !== N; k++) { await page.keyboard.press(v > N ? 'ArrowLeft' : 'ArrowRight'); await L.sleep(400); v = +(await range.inputValue()); }
log.push('items ' + v + ', layout ' + ((await at('Grid')).length ? 'Grid' : 'NOT GRID'));
await page.keyboard.press('Escape'); await L.sleep(600); await page.keyboard.press('Escape'); await L.sleep(600);
log.push('area ' + (await L.geom(id)).area);
log.push('shown ' + await L.fr().evaluate((id) => document.querySelectorAll(`[data-block-id="${id}"].fe-block .summary-item`).length, id));
await shot(); return log.join('\n');
