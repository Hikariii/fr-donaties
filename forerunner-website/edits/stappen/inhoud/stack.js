// Stack text blocks in one column of one section, one paragraph per block, each block as many rows as its text needs.
// env SLUG, SPEC (json file): {"si":<section index>, "c1":<col line>, "c2":<col line>, "row":<first row line>,
//   "items":[{"id":"<existing block id to reuse>" (optional), "html":"<h3>..</h3>" | "<p>..</p>"}],
//   "del":["<block id>", ...]  (old blocks of this section to delete first)}
// A new block lands at the top left of the section (rows 1-3, cols 2-10) with focus: it is moved with the arrow keys
// first (only the focused block moves), then sized. Rows are counted with the base row pitch, because the grid rows
// stretch around overflowing text in the editor. Changes the page; does not save.
const SLUG = env.SLUG; const S = JSON.parse(fs.readFileSync(env.SPEC, 'utf8'));
if (!L.fr() || !L.fr().url().split(/[?#]/)[0].endsWith('/' + SLUG)) return 'ABORT wrong page ' + (L.fr() && L.fr().url());
if ((await L.fr().evaluate(() => innerWidth)) < 800) return 'ABORT phone view is on; switch to Desktop View';
const secOf = (id) => L.fr().evaluate((id) => { const b = document.querySelector(`[data-block-id="${id}"].fe-block`); if (!b || !b.closest('main')) return -1; return [...document.querySelectorAll('section.page-section')].indexOf(b.closest('section.page-section')); }, id);
for (const id of [...(S.del || []), ...S.items.filter(i => i.id).map(i => i.id)]) if ((await secOf(id)) !== S.si) return 'ABORT block ' + id + ' not in section ' + S.si;
const out = [];
const esc = async () => { await page.keyboard.press('Escape'); await L.sleep(300); await page.keyboard.press('Escape'); await L.sleep(300); };
for (const id of (S.del || [])) { await esc(); await L.deleteBlock(id); const still = (await secOf(id)) >= 0; out.push('del ' + id + (still ? ' FAILED' : ' ok')); if (still) return out.join('\n'); }
const pitch = () => L.fr().evaluate((si) => { const fe = document.querySelectorAll('section.page-section')[si].querySelector('.fluid-engine'); const cs = getComputedStyle(fe); return Math.min(...cs.gridTemplateRows.split(' ').map(parseFloat)) + parseFloat(cs.rowGap); }, S.si);
const gap = await L.fr().evaluate((si) => parseFloat(getComputedStyle(document.querySelectorAll('section.page-section')[si].querySelector('.fluid-engine')).rowGap), S.si);
const contentH = (id) => L.fr().evaluate((id) => { const b = document.querySelector(`[data-block-id="${id}"].fe-block`); const c = b.querySelector('.ProseMirror') || b.querySelector('.sqs-html-content'); const r = c.getBoundingClientRect(); let h = 0; for (const e of c.children) { const q = e.getBoundingClientRect(); h = Math.max(h, q.bottom - r.top); } return Math.ceil(h); }, id);
const area = async (id) => (await L.geom(id)).area.split('/').map(x => parseInt(x));
// move a block with the arrow keys (they also add rows to the grid); presses get lost when sent fast
const moveTo = async (id, r, c) => {
  let [a1, b1] = await area(id); let last = '', same = 0;
  let grown = 0;
  for (let t = 0; t < 6 * (r + c) && (a1 !== r || b1 !== c); t++) {
    if (same >= 2) {
      await esc(); await L.select(id); same = 0;
      // stuck going down: the grid ends here (arrows do not add rows below an overflowing block). Grow it by
      // dragging this block's bottom edge 3 rows down; the caller sets the final size after the move.
      if (a1 < r && grown < 5) { const [, , a2, c2] = await area(id); await L.setRect(id, a1, b1, a2 + 3, c2); grown++; await L.select(id); }
    }
    await page.keyboard.press(a1 < r ? 'ArrowDown' : a1 > r ? 'ArrowUp' : b1 < c ? 'ArrowRight' : 'ArrowLeft'); await L.sleep(250);
    [a1, b1] = await area(id); const now = a1 + '/' + b1; same = now === last ? same + 1 : 0; last = now;
  }
  return (a1 !== r || b1 !== c) ? `block ${id} at ${a1}/${b1}, wanted ${r}/${c}` : null;
};
let r = S.row;
for (const it of S.items) {
  await esc();
  let id = it.id;
  if (!id) {
    id = await L.addBlock('text', S.si);
    if (!id) return out.join('\n') + '\nABORT no new block';
    const focused = await L.fr().evaluate((id) => document.activeElement && document.activeElement.getAttribute('data-block-id') === id, id);
    if (!focused) return out.join('\n') + '\nABORT new block ' + id + ' has no focus';
    const m = await moveTo(id, r, S.c1); if (m) return out.join('\n') + '\nABORT ' + m;
    await L.select(id); await L.setRect(id, r, S.c1, r + 2, S.c2);
    await L.pasteIn(id, it.html); await L.sleep(900);
  } else {
    await L.replaceText(id, it.html);
    await esc();
    const m = await moveTo(id, r, S.c1); if (m) return out.join('\n') + '\nABORT ' + m;
  }
  await esc(); await L.sleep(400);
  const h = await contentH(id); const p = await pitch();
  const k = Math.max(1, Math.ceil((h + gap) / p - 0.05));
  await L.select(id); await L.setRect(id, r, S.c1, r + k, S.c2); await L.sleep(800);
  const [x1, y1, x2, y2] = await area(id);
  const txt = (await L.blockText(id)).slice(0, 40);
  out.push(`${id} ${x1}/${y1}/${x2}/${y2} rows=${k} h=${h}${(x1 !== r || x2 !== r + k || y1 !== S.c1 || y2 !== S.c2) ? ' WRONG AREA' : ''} | ${txt}`);
  r = Math.max(r + k, x2); // a block can end lower than asked (margins of a quote): continue below it
}
await esc();
await page.screenshot({ path: cfg.out('shot.png'), scale: 'css' });
return out.join('\n') + '\nnext row ' + r;
