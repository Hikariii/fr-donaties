// env SLUG, IDS (top-down), ROW, C1: phone view: move each block to the next free row (keeps its span), one after the other
if (!L.fr().url().split(/[?#]/)[0].endsWith('/' + env.SLUG)) return 'ABORT wrong page';
const area = async (id) => (await L.geom(id)).area.split('/').map(x => parseInt(x));
let r = +env.ROW; const c = +env.C1; const out = [];
for (const id of env.IDS.split(' ')) {
  await page.keyboard.press('Escape'); await L.sleep(300); await L.scrollToBlock(id); await L.select(id);
  let [a, b] = await area(id); let last = '', same = 0;
  for (let t = 0; t < 120 && (a !== r || b !== c); t++) {
    if (same >= 2) { await page.keyboard.press('Escape'); await L.sleep(300); await L.select(id); same = 0; }
    await page.keyboard.press(a < r ? 'ArrowDown' : a > r ? 'ArrowUp' : b < c ? 'ArrowRight' : 'ArrowLeft'); await L.sleep(250);
    [a, b] = await area(id); const now = a + '/' + b; same = now === last ? same + 1 : 0; last = now;
  }
  const ar = await area(id); out.push(id.slice(-6) + ' ' + ar.join('/')); if (ar[0] !== r) { out.push('STUCK'); break; } r = ar[2];
}
return out.join('\n') + '\nnext ' + r;
