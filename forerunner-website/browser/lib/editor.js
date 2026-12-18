// Helpers for the Squarespace Fluid Engine editor. The runner passes them to every step as L.
// Content lives in an iframe (L.fr()); toolbars and panels live in the main page.
module.exports = (page, cfg) => {
  const L = {};
  L.fr = () => page.frames().find(f => /squarespace\.com\/[a-z0-9-]+([?#].*)?$/.test(f.url()) && !/config/.test(f.url()));
  L.sleep = (ms) => page.waitForTimeout(ms);
  L.off = async () => { const b = await page.locator('iframe').first().boundingBox(); return { x: b.x, y: b.y }; };
  // sections in the editor frame
  L.sections = () => L.fr().evaluate(() => [...document.querySelectorAll('section.page-section')].map((s, i) => ({ i, id: s.getAttribute('data-section-id'), blocks: s.querySelectorAll('.fe-block').length, theme: s.getAttribute('data-section-theme'), h: Math.round(s.getBoundingClientRect().height) })));
  L.blocks = (si) => L.fr().evaluate((si) => {
    const s = document.querySelectorAll('section.page-section')[si];
    return [...s.querySelectorAll('.fe-block')].map(b => ({ id: b.getAttribute('data-block-id'), area: getComputedStyle(b).gridArea, type: (b.querySelector('.sqs-block')?.className.match(/sqs-block-(\w+)/) || [])[1], text: (b.innerText || '').slice(0, 40).replace(/\n/g, ' | ') }));
  }, si);
  L.scrollTo = async (sel, si) => { await L.fr().evaluate(([sel, si]) => { const s = document.querySelectorAll('section.page-section')[si]; (sel ? s.querySelector(sel) : s).scrollIntoView({ block: 'start' }); window.scrollBy(0, -100); }, [sel, si]); await L.sleep(500); };
  // geometry of a block in page coords + grid track info
  L.geom = async (blockId) => {
    const o = await L.off();
    return await L.fr().evaluate(([id, ox, oy]) => {
      const b = document.querySelector(`[data-block-id="${id}"].fe-block`);
      const fe = b.closest('.fluid-engine');
      const cs = getComputedStyle(fe);
      const cols = cs.gridTemplateColumns.split(' ').map(parseFloat), rows = cs.gridTemplateRows.split(' ').map(parseFloat);
      const gap = parseFloat(cs.columnGap);
      const fr = fe.getBoundingClientRect(), br = b.getBoundingClientRect();
      // line positions (1-based line n = start of track n)
      const xl = [fr.left], yl = [fr.top];
      for (let i = 0; i < cols.length; i++) xl.push(xl[i] + cols[i] + gap);
      for (let i = 0; i < rows.length; i++) yl.push(yl[i] + rows[i] + gap);
      // lines below the grid: extrapolate with the base row pitch, so a drag can add rows
      const pitch = Math.min(...rows) + gap; for (let i = 0; i < 80; i++) yl.push(yl[yl.length - 1] + pitch);
      return { area: getComputedStyle(b).gridArea, br: { l: br.left + ox, t: br.top + oy, r: br.right + ox, b: br.bottom + oy }, xl: xl.map(v => v + ox), yl: yl.map(v => v + oy), gap, ncols: cols.length, nrows: rows.length };
    }, [blockId, o.x, o.y]);
  };
  L.drag = async (x1, y1, x2, y2) => {
    await page.mouse.move(x1, y1); await L.sleep(120); await page.mouse.down(); await L.sleep(120);
    const n = 14; for (let i = 1; i <= n; i++) { await page.mouse.move(x1 + (x2 - x1) * i / n, y1 + (y2 - y1) * i / n); await L.sleep(25); }
    await L.sleep(120); await page.mouse.up(); await L.sleep(700);
  };
  // select block by clicking its handle area safely: use keyboard focus on the block element
  L.select = async (blockId) => { await L.fr().evaluate((id) => document.querySelector(`[data-block-id="${id}"].fe-block`).focus(), blockId); await L.sleep(300); };
  // set grid area r1/c1/r2/c2 (lines; end exclusive) by dragging edge-midpoint handles
  L.setRect = async (blockId, r1, c1, r2, c2) => {
    const parse = (a) => a.split('/').map(s => parseInt(s));
    for (let attempt = 0; attempt < 4; attempt++) {
      let g = await L.geom(blockId);
      let [cr1, cc1, cr2, cc2] = parse(g.area);
      if (cr1 === r1 && cc1 === c1 && cr2 === r2 && cc2 === c2) return g.area;
      const mx = (g.br.l + g.br.r) / 2, my = (g.br.t + g.br.b) / 2;
      const cx = (c) => (g.xl[c - 1] + g.xl[c]) / 2 - 0;       // centre of column track c (1-based)
      const cy = (r) => (g.yl[r - 1] + g.yl[r]) / 2;
      if (c2 !== cc2) { await L.drag(g.br.r, my, g.xl[c2 - 1] - g.gap - 2, my); g = await L.geom(blockId); }
      if (r2 !== cr2) { const mx2 = (g.br.l + g.br.r) / 2; await L.drag(mx2, g.br.b, mx2, g.yl[r2 - 1] - g.gap - 2); g = await L.geom(blockId); }
      if (c1 !== cc1) { const my2 = (g.br.t + g.br.b) / 2; await L.drag(g.br.l, my2, g.xl[c1 - 1] + 2, my2); g = await L.geom(blockId); }
      if (r1 !== cr1) { const mx2 = (g.br.l + g.br.r) / 2; await L.drag(mx2, g.br.t, mx2, g.yl[r1 - 1] + 2); g = await L.geom(blockId); }
    }
    return (await L.geom(blockId)).area;
  };
  // replace the content of a text block with html (paste) ; returns resulting innerHTML length
  L.setText = async (blockId, html) => {
    const o = await L.off();
    const r = await L.fr().evaluate((id) => { const b = document.querySelector(`[data-block-id="${id}"].fe-block`); b.scrollIntoView({block:'center'}); const t = b.querySelector('.sqs-html-content') || b; const r = t.getBoundingClientRect(); return { x: r.left + 20, y: r.top + 12 }; }, blockId);
    await L.sleep(400);
    const r2 = await L.fr().evaluate((id) => { const b = document.querySelector(`[data-block-id="${id}"].fe-block`); const t = b.querySelector('.sqs-html-content') || b; const r = t.getBoundingClientRect(); return { x: r.left + 20, y: r.top + 12 }; }, blockId);
    await page.mouse.click(r2.x + o.x, r2.y + o.y); await L.sleep(500);
    await page.keyboard.press('Meta+A'); await page.keyboard.press('Backspace'); await L.sleep(200);
    const ok = await L.fr().evaluate((html) => {
      const el = document.querySelector('.ProseMirror-focused'); if (!el) return 'nofocus';
      const dt = new DataTransfer(); dt.setData('text/html', html); dt.setData('text/plain', 'x');
      el.dispatchEvent(new ClipboardEvent('paste', { clipboardData: dt, bubbles: true, cancelable: true })); return 'ok';
    }, html);
    await L.sleep(800);
    return ok;
  };
  const PAL = { text: [107, 298], image: [252, 298], button: [107, 348] };
  // select a section by clicking its empty right margin, then add a block of a type; returns new block id
  // scroll the editor frame until `getTop()` (frame coords) is within [lo,hi]; uses wheel events (programmatic scroll does not work reliably)
  L.scrollUntil = async (fn, arg, lo, hi) => {
    for (let k = 0; k < 12; k++) {
      const t = await L.fr().evaluate(fn, arg);
      if (t >= lo && t <= hi) return t;
      const d = t - (lo + hi) / 2;
      await page.mouse.move(700, 450);
      await page.mouse.wheel(0, Math.max(-1500, Math.min(1500, d)));
      await L.sleep(900);
    }
    return null;
  };
  L.scrollToSection = (si) => L.scrollUntil((si) => document.querySelectorAll('section.page-section')[si].getBoundingClientRect().top, si, 110, 260);
  L.scrollToBlock = (id) => L.scrollUntil((id) => { const r = document.querySelector(`[data-block-id="${id}"].fe-block`).getBoundingClientRect(); return (r.top + r.bottom) / 2; }, id, 250, 520);
  L.selectSection = async (si) => {
    const o = await L.off();
    for (let k = 0; k < 3; k++) {
      await L.scrollToSection(si);
      const r = await L.fr().evaluate((si) => { const s = document.querySelectorAll('section.page-section')[si].getBoundingClientRect(); return { t: s.top, b: s.bottom }; }, si);
      let cy = null;
      if (r.t > 70 && r.t < 700) cy = r.t + 25; else if (r.b > 90 && r.b < 800) cy = r.b - 20;
      else if (r.t <= 70 && r.b > 200) cy = 100; // first section under the fixed site header: its top padding sits just below the header
      if (cy !== null) {
        await page.mouse.click(300, cy + o.y); await L.sleep(900);
        const vis = await page.evaluate(() => [...document.querySelectorAll('[data-test="toolbar-button-settings"]')].filter(b => getComputedStyle(b).visibility === 'visible' && b.getBoundingClientRect().top > 60 && b.getBoundingClientRect().top < 800).length
          || [...document.querySelectorAll('button')].filter(b => /^edit section$/i.test(b.textContent.trim()) && getComputedStyle(b).visibility === 'visible' && b.getBoundingClientRect().top > 60 && b.getBoundingClientRect().top < 800).length);
        if (vis) return;
      }
    }
    await page.screenshot({ path: cfg.out('select-fail.png') });
    throw new Error('could not select section ' + si);
  };
  L.addBlock = async (type, si) => {
    const before = await L.fr().evaluate(() => [...document.querySelectorAll('.fe-block')].map(b => b.getAttribute('data-block-id')));
    await L.selectSection(si);
    await page.locator('button:visible', { hasText: /add block/i }).first().click({ timeout: 8000 });
    await L.sleep(1200);
    const label = { text: 'Text', image: 'Image', button: 'Button' }[type];
    const o = await L.off();
    let pos = null; for (let k = 0; k < 8 && !pos; k++) { pos = await L.fr().evaluate((label) => { const e = [...document.querySelectorAll('[role="button"]')].find(e => e.textContent.trim() === label && e.getBoundingClientRect().width > 0); if (!e) return null; const r = e.getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2 }; }, label); if (!pos) await L.sleep(500); }
    if (!pos) { await page.screenshot({ path: cfg.out('palette-fail.png') }); throw new Error('palette item not found ' + label); }
    await page.mouse.click(pos.x + o.x, pos.y + o.y);
    await L.sleep(2500);
    const ids = await L.newBlockId(before);
    return ids[0];
  };
  L.pasteFocused = async (html) => {
    return await L.fr().evaluate((html) => {
      const el = document.querySelector('.ProseMirror-focused') || document.querySelector('.ProseMirror'); if (!el) return 'nofocus'; el.focus();
      const dt = new DataTransfer(); dt.setData('text/html', html); dt.setData('text/plain', 'x');
      el.dispatchEvent(new ClipboardEvent('paste', { clipboardData: dt, bubbles: true, cancelable: true })); return 'ok';
    }, html);
  };
  L.pasteIn = async (blockId, html) => {
    return await L.fr().evaluate(([id, html]) => {
      const b = document.querySelector(`[data-block-id="${id}"].fe-block`);
      const el = b && b.querySelector('.ProseMirror'); if (!el) return 'noeditor';
      el.focus();
      const dt = new DataTransfer(); dt.setData('text/html', html); dt.setData('text/plain', 'x');
      el.dispatchEvent(new ClipboardEvent('paste', { clipboardData: dt, bubbles: true, cancelable: true })); return 'ok';
    }, [blockId, html]);
  };
  // configure a button block (must exist): text, url, newTab
  L.setButton = async (blockId, text, url, newTab) => {
    await L.blurFor(blockId);
    await L.pick(blockId);
    const g = await L.geom(blockId);
    await page.mouse.click(g.br.l + 27, g.br.t - 38); await L.sleep(1200);
    const ti = page.locator('input[aria-label="Text"]');
    if (!(await ti.count())) { await page.mouse.click(g.br.l + 27, g.br.t - 38); await L.sleep(1500); }
    if (!(await ti.count())) { await page.screenshot({ path: cfg.out('button-fail.png') }); throw new Error('no button panel'); }
    await ti.click(); await L.sleep(200);
    if (!(await page.evaluate(() => document.activeElement && document.activeElement.getAttribute('aria-label') === 'Text'))) throw new Error('button text input not focused');
    await page.keyboard.press('Meta+A'); await page.keyboard.type(text); await L.sleep(300);
    if (await L.clickText('REMOVE LINK')) await L.sleep(900);
    if (!(await L.clickText('ATTACH LINK'))) throw new Error('no ATTACH LINK'); await L.sleep(900);
    if (!(await page.evaluate(() => document.activeElement && document.activeElement.tagName === 'INPUT'))) throw new Error('link input not focused');
    await page.keyboard.type(url); await page.keyboard.press('Enter'); await L.sleep(1000);
    if (newTab) { await page.getByText('Open link in new tab').first().click(); await L.sleep(500); }
    const st = await page.evaluate(() => [...document.querySelectorAll('input[aria-label="Text"]')].map(e => e.value));
    return st;
  };
  // open section settings (Design tab) of section si
  L.openSectionDesign = async (si) => {
    await L.selectSection(si);
    await page.locator('[data-test="toolbar-button-settings"]:visible').filter({ has: page.locator('xpath=self::*') }).last().click({ timeout: 8000 }); await L.sleep(1500);
    await page.getByText('Design', { exact: true }).first().click(); await L.sleep(600);
  };
  L.setRowCount = async (si, n) => {
    await L.openSectionDesign(si);
    // row count input is the first text-like input in the panel: find by label
    const inp = page.locator('input[aria-label="Row Count"], input[name="rowCount"]');
    let ok = false;
    if (await inp.count()) { await inp.first().click(); ok = true; }
    else { const g = await page.evaluate(() => { const e = [...document.querySelectorAll('*')].find(e => e.children.length === 0 && e.textContent.trim() === 'Row Count'); const r = e.getBoundingClientRect(); return { x: r.right + 120, y: r.top + 8 }; }); await page.mouse.click(g.x, g.y); }
    await page.keyboard.press('Meta+A'); await page.keyboard.type(String(n)); await page.keyboard.press('Tab'); await L.sleep(800);
    await page.mouse.click(700, 100).catch(() => {}); await L.sleep(500);
    return (await L.sections())[si];
  };
  // place a NEW block (default area at top-left): move with arrow keys, then size with right/bottom edge drags
  L.placeNew = async (blockId, r1, c1, r2, c2) => {
    await L.scrollToBlock(blockId);
    await L.select(blockId);
    let g = await L.geom(blockId);
    let [cr1, cc1, cr2, cc2] = g.area.split('/').map(x => parseInt(x));
    for (let i = 0; i < r1 - cr1; i++) { await page.keyboard.press('ArrowDown'); await L.sleep(120); }
    for (let i = 0; i < c1 - cc1; i++) { await page.keyboard.press('ArrowRight'); await L.sleep(120); }
    await L.sleep(300);
    return await L.setRect(blockId, r1, c1, r2, c2);
  };
  L.uploadImage = async (blockId, file) => {
    await L.scrollToBlock(blockId);
    const g = await L.geom(blockId);
    await page.mouse.click((g.br.l + g.br.r) / 2, (g.br.t + g.br.b) / 2); await L.sleep(1200);
    const [fc] = await Promise.all([page.waitForEvent('filechooser', { timeout: 8000 }).catch(() => null), page.getByText('Upload file', { exact: true }).first().click({ timeout: 5000 })]);
    if (!fc) throw new Error('no filechooser');
    await fc.setFiles(file);
    for (let k = 0; k < 30; k++) { await L.sleep(1000); const has = await L.fr().evaluate((id) => !!document.querySelector(`[data-block-id="${id}"].fe-block img`), blockId); if (has) break; }
    await L.sleep(1500);
    return await L.fr().evaluate((id) => { const i = document.querySelector(`[data-block-id="${id}"].fe-block img`); return i ? [i.currentSrc.slice(-60), i.alt] : null; }, blockId);
  };
  // click a visible leaf element by exact text, searching main page and frames
  L.clickText = async (text) => {
    const o = await L.off();
    const fn = (text) => { const e = [...document.querySelectorAll('*')].find(e => e.children.length === 0 && e.textContent.trim().toLowerCase() === text.toLowerCase() && e.getBoundingClientRect().width > 0 && getComputedStyle(e).visibility === 'visible'); if (!e) return null; const r = e.getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2 }; };
    let p = await page.evaluate(fn, text);
    if (p) { await page.mouse.click(p.x, p.y); return 'page'; }
    p = await L.fr().evaluate(fn, text);
    if (p) { await page.mouse.click(p.x + o.x, p.y + o.y); return 'frame'; }
    return null;
  };
  L.setAlt = async (blockId, alt) => {
    const labelPos = () => page.evaluate(() => { const lab = [...document.querySelectorAll('*')].find(e => e.children.length === 0 && /^image alt text$/i.test(e.textContent.trim()) && e.getBoundingClientRect().width > 0); if (!lab) return null; lab.scrollIntoView({ block: 'center' }); const inputs = [...document.querySelectorAll('input[type="text"],textarea')].filter(e => e.getBoundingClientRect().width > 0 && e.getBoundingClientRect().top > lab.getBoundingClientRect().top - 5); const i = inputs[0]; if (!i) return null; const r = i.getBoundingClientRect(); return { x: r.left + 40, y: r.top + r.height / 2 }; });
    let pos = await labelPos();
    if (!pos) {
      await L.scrollToBlock(blockId);
      await L.select(blockId);
      const g = await L.geom(blockId);
      await page.mouse.click(g.br.l + 27, g.br.t - 38); await L.sleep(1800);
      pos = await labelPos(); await L.sleep(500); pos = await labelPos();
    }
    if (!pos) { await page.screenshot({ path: cfg.out('alt-fail.png') }); throw new Error('alt field not found'); }
    await page.mouse.click(pos.x, pos.y); await L.sleep(300);
    const focused = await page.evaluate(() => { const a = document.activeElement; return a && (a.tagName === 'INPUT' || a.tagName === 'TEXTAREA'); });
    if (!focused) { await page.screenshot({ path: cfg.out('alt-fail.png') }); throw new Error('alt input not focused'); }
    await page.keyboard.press('Meta+A'); await page.keyboard.type(alt); await page.keyboard.press('Tab'); await L.sleep(800);
    return await page.evaluate(() => [...document.querySelectorAll('input[type="text"],textarea')].filter(e => e.getBoundingClientRect().width > 0).map(e => e.value).slice(-2));
  };
  L.closePanel = async (si) => { const o = await L.off(); const r = await L.fr().evaluate((si) => { const s = document.querySelectorAll('section.page-section')[si].getBoundingClientRect(); return { t: s.top }; }, si); await page.mouse.click(700, Math.min(Math.max(r.t + o.y + 22, 120), 800)); await L.sleep(500); };
  L.addText = async (si, html, r1, c1, r2, c2) => {
    const id = await L.addBlock('text', si);
    await L.placeNew(id, r1, c1, r2, c2);
    const r = await L.pasteIn(id, html);
    await L.sleep(900);
    const g = await L.geom(id);
    return { id, paste: r, area: g.area };
  };
  L.addButton = async (si, text, url, newTab, r1, c1, r2, c2) => {
    const id = await L.addBlock('button', si);
    await L.placeNew(id, r1, c1, r2, c2);
    await L.setButton(id, text, url, newTab);
    await L.closePanel(si);
    return { id, area: (await L.geom(id)).area };
  };
  // section design: row count + height S (panel must be closed afterwards)
  L.sectionDesign = async (si, rows, heightS) => {
    await L.openSectionDesign(si);
    const inp = await page.evaluate(() => { const e = [...document.querySelectorAll('*')].find(e => e.children.length === 0 && e.textContent.trim() === 'Row Count' && e.getBoundingClientRect().width > 0); const r = e.getBoundingClientRect(); return { x: r.right + 140, y: r.top + 8 }; });
    await page.mouse.click(inp.x, inp.y); await L.sleep(300);
    const foc = await page.evaluate(() => { const a = document.activeElement; return a && a.tagName === 'INPUT'; });
    if (!foc) throw new Error('row count not focused');
    await page.keyboard.press('Meta+A'); await page.keyboard.type(String(rows)); await L.sleep(300);
    const val = await page.evaluate(() => document.activeElement && document.activeElement.value);
    if (String(val) !== String(rows)) { await page.keyboard.press('Meta+A'); await page.keyboard.press('Backspace'); await page.keyboard.type(String(rows)); await L.sleep(300); }
    await page.keyboard.press('Tab'); await L.sleep(800);
    if (heightS) {
      const h = await page.evaluate(() => { const lab = [...document.querySelectorAll('*')].find(e => e.children.length === 0 && e.textContent.trim() === 'Height' && e.getBoundingClientRect().width > 0); if (!lab) return null; const r0 = lab.getBoundingClientRect(); const sBtn = [...document.querySelectorAll('label')].find(b => b.textContent.trim() === 'S' && Math.abs(b.getBoundingClientRect().top - r0.top) < 25 && b.getBoundingClientRect().width > 0); if (!sBtn) return null; const r = sBtn.getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2 }; });
      if (h) { await page.mouse.click(h.x, h.y); await L.sleep(800); }
    }
    const cls = await L.fr().evaluate((si) => document.querySelectorAll('section.page-section')[si].className.replace(/\s+/g, ' '), si);
    await L.closePanel(si);
    return cls;
  };
  // set section color theme by label text (e.g. 'LIGHT 1'); panel opened on Colors tab
  L.setTheme = async (si, label) => {
    await L.selectSection(si);
    await page.locator('[data-test="toolbar-button-settings"]:visible').filter({ has: page.locator('xpath=self::*') }).last().click({ timeout: 8000 }); await L.sleep(1500);
    await page.getByText('Colors', { exact: true }).first().click(); await L.sleep(1000);
    const pos = await page.evaluate((label) => { const e = [...document.querySelectorAll('*')].find(e => e.children.length === 0 && e.textContent.trim().toUpperCase() === label && e.getBoundingClientRect().width > 0); if (!e) return null; e.scrollIntoView({ block: 'center' }); const r = e.getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2 }; }, label);
    if (!pos) throw new Error('theme not found ' + label);
    await L.sleep(400);
    const pos2 = await page.evaluate((label) => { const e = [...document.querySelectorAll('*')].find(e => e.children.length === 0 && e.textContent.trim().toUpperCase() === label && e.getBoundingClientRect().width > 0); const r = e.getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2 }; }, label);
    await page.mouse.click(pos2.x, pos2.y); await L.sleep(900);
    const th = await L.fr().evaluate((si) => document.querySelectorAll('section.page-section')[si].getAttribute('data-section-theme'), si);
    await L.closePanel(si);
    return th;
  };
  // toolbar action on the selected section: duplicate|up|down|delete
  L.sectionTool = async (what) => {
    const pos = await page.evaluate((what) => { const b = [...document.querySelectorAll(`[data-test="toolbar-button-${what}"]`)].find(b => getComputedStyle(b).visibility === 'visible' && b.getBoundingClientRect().top > 60 && b.getBoundingClientRect().top < 800); if (!b) return null; const r = b.getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2 }; }, what);
    if (!pos) throw new Error('no section tool ' + what);
    await page.mouse.click(pos.x, pos.y); await L.sleep(2500);
  };
  L.sectionSummary = async () => (await L.sections()).map(s => s.i + ':' + s.theme + ':' + s.blocks + ':' + s.h).join(' | ');
  // replace all content of an existing text block with html
  L.replaceText = async (blockId, html) => {
    await L.scrollToBlock(blockId);
    const o = await L.off();
    let focused = false;
    for (let k = 0; k < 4 && !focused; k++) {
      const r = await L.fr().evaluate((id) => { const b = document.querySelector(`[data-block-id="${id}"].fe-block`); const t = b.querySelector('p,h1,h2,h3,h4,li') || b; const r = t.getBoundingClientRect(); return { x: r.left + Math.min(40, r.width / 2), y: r.top + r.height / 2 }; }, blockId);
      await page.mouse.click(r.x + o.x, r.y + o.y); await L.sleep(800);
      focused = await L.fr().evaluate((id) => !!document.querySelector(`[data-block-id="${id}"].fe-block .ProseMirror-focused`), blockId);
    }
    if (!focused) throw new Error('editor not focused');
    await page.keyboard.press('Meta+A'); await L.sleep(400);
    const selLen = await L.fr().evaluate(() => String(getSelection()).length);
    const res = await L.fr().evaluate(([id, html]) => {
      const b = document.querySelector(`[data-block-id="${id}"].fe-block`); const el = b.querySelector('.ProseMirror');
      const dt = new DataTransfer(); dt.setData('text/html', html); dt.setData('text/plain', 'x');
      el.dispatchEvent(new ClipboardEvent('paste', { clipboardData: dt, bubbles: true, cancelable: true })); return 'ok';
    }, [blockId, html]);
    await L.sleep(900);
    return res + ' sel=' + selLen;
  };
  L.deleteBlock = async (blockId) => {
    await L.scrollToBlock(blockId);
    await L.select(blockId);
    const ed = await L.fr().evaluate((id) => !!document.querySelector(`[data-block-id="${id}"].fe-block .ProseMirror-focused`), blockId);
    if (ed) throw new Error('block in edit mode, not deleting');
    await page.keyboard.press('Backspace'); await L.sleep(900);
  };
  L.blockText = (id) => L.fr().evaluate((id) => document.querySelector(`[data-block-id="${id}"].fe-block`).innerText.replace(/\n+/g, ' | ').slice(0, 400), id);
  L.replaceImage = async (blockId, file, alt) => {
    await L.blurFor(blockId);
    await L.pick(blockId);
    const before = await L.fr().evaluate((id) => document.querySelector(`[data-block-id="${id}"].fe-block img`)?.currentSrc, blockId);
    const g = await L.geom(blockId);
    const open = await page.evaluate(() => [...document.querySelectorAll('*')].some(e => e.children.length === 0 && e.textContent.trim().toLowerCase() === 'replace' && getComputedStyle(e).visibility === 'visible' && e.getBoundingClientRect().width > 0));
    if (!open) { await page.mouse.click(g.br.l + 27, g.br.t - 38); await L.sleep(1500); }
    const where = await L.clickText('REPLACE'); await L.sleep(1200);
    if (!where) { await page.screenshot({ path: cfg.out('replace-fail.png') }); throw new Error('no REPLACE'); }
    const [fc] = await Promise.all([page.waitForEvent('filechooser', { timeout: 8000 }).catch(() => null), L.clickText('Upload file')]);
    if (!fc) { await page.screenshot({ path: cfg.out('replace-fail.png') }); throw new Error('no filechooser'); }
    await fc.setFiles(file);
    for (let k = 0; k < 40; k++) { await L.sleep(1000); const now = await L.fr().evaluate((id) => document.querySelector(`[data-block-id="${id}"].fe-block img`)?.currentSrc, blockId); if (now && now !== before) break; }
    await L.sleep(2000);
    const r = await L.setAlt(blockId, alt);
    return r;
  };
  // click a block toolbar button by aria-label (Edit, Duplicate, Remove, Pin ...) for the selected block
  L.blockTool = async (label) => {
    let pos = null;
    for (let k = 0; k < 8 && !pos; k++) {
      pos = await page.evaluate((label) => { const b = [...document.querySelectorAll(`button[aria-label="${label}"]`)].find(b => getComputedStyle(b).visibility === 'visible' && b.getBoundingClientRect().top > 60 && b.getBoundingClientRect().left > 0); if (!b) return null; const r = b.getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2 }; }, label);
      if (!pos) await L.sleep(500);
    }
    if (!pos) throw new Error('no block tool ' + label);
    await page.mouse.click(pos.x, pos.y); await L.sleep(1200);
  };
  L.sectionOf = (id) => L.fr().evaluate((id) => { const b = document.querySelector(`[data-block-id="${id}"].fe-block`); return [...document.querySelectorAll('section.page-section')].indexOf(b.closest('section.page-section')); }, id);
  // leave any text editing / panel state by clicking the padding of the block's section
  L.blurFor = async (id) => {
    await L.scrollToBlock(id);
    const o = await L.off();
    const r = await L.fr().evaluate((id) => { const s = document.querySelector(`[data-block-id="${id}"].fe-block`).closest('section.page-section').getBoundingClientRect(); return { t: s.top, b: s.bottom }; }, id);
    const cy = (r.t > 70 && r.t < 700) ? r.t + 25 : r.b - 20;
    await page.mouse.click(300, cy + o.y); await L.sleep(700);
  };
  // really select a non-text block with a mouse click on its centre (shows handles + toolbar)
  L.pick = async (id) => {
    await L.scrollToBlock(id);
    const g = await L.geom(id);
    await page.mouse.click((g.br.l + g.br.r) / 2, (g.br.t + g.br.b) / 2); await L.sleep(900);
    await L.select(id);
  };
  L.newBlockId = async (before) => { const now = await L.fr().evaluate(() => [...document.querySelectorAll('.fe-block')].map(b => b.getAttribute('data-block-id'))); return now.filter(i => !before.includes(i)); };
  return L;
};
