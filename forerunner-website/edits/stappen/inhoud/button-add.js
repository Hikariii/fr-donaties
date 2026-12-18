// env SLUG, SI, TEXT, URL, RECT "r1/c1/r2/c2": add a button block, move it with the arrows, size it, set text and link
if (!L.fr().url().split(/[?#]/)[0].endsWith('/' + env.SLUG)) return 'ABORT wrong page';
const [r1, c1, r2, c2] = env.RECT.split('/').map(Number);
const id = await L.addBlock('button', +env.SI);
const area = async () => (await L.geom(id)).area.split('/').map(x => parseInt(x));
let [a, b] = await area(); let last = '', same = 0;
for (let t = 0; t < 6 * (r1 + c1) && (a !== r1 || b !== c1); t++) {
  if (same >= 2) { await page.keyboard.press('Escape'); await L.sleep(300); await L.select(id); same = 0; }
  await page.keyboard.press(a < r1 ? 'ArrowDown' : a > r1 ? 'ArrowUp' : b < c1 ? 'ArrowRight' : 'ArrowLeft'); await L.sleep(250);
  [a, b] = await area(); const now = a + '/' + b; same = now === last ? same + 1 : 0; last = now;
}
await L.select(id); await L.setRect(id, r1, c1, r2, c2);
await L.setButton(id, env.TEXT, env.URL, false); await L.closePanel(+env.SI);
const href = await L.fr().evaluate((id) => { const a = document.querySelector(`[data-block-id="${id}"].fe-block a`); return a ? a.getAttribute('href') + ' | ' + a.innerText : 'no link'; }, id);
return id + ' ' + (await area()).join('/') + ' ' + href;
