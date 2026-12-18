// the section panel is open (secset.js). env SECID, A: sets the anchor
const {SECID,A}=process.env;
await page.mouse.move(1240,600); await page.mouse.wheel(0,1500); await L.sleep(1200);
const q=await page.evaluate(()=>{const e=[...document.querySelectorAll('input')].find(e=>/Add name/i.test((e.getAttribute('aria-label')||'')+(e.placeholder||''))&&e.getBoundingClientRect().width>0);if(!e)return null;e.scrollIntoView({block:'nearest'});const r=e.getBoundingClientRect();return [r.left+40,r.top+r.height/2]});
if(!q) return 'no anchor field'; await page.mouse.click(...q); await L.sleep(300); await page.keyboard.press('Meta+A'); await page.keyboard.press('Backspace'); if(A) await page.keyboard.type(A); await page.keyboard.press('Tab'); await L.sleep(1000);
await page.mouse.click(700,75); await L.sleep(900);
await page.screenshot({path:cfg.out('shot.png'),scale:'css'});
return (await L.fr().evaluate(()=>[...document.querySelectorAll('section.page-section')].map(s=>s.getAttribute('data-section-id').slice(-4)+'#'+s.id))).join(' ');
