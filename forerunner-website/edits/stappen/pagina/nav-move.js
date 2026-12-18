// Run with --window nav after nav-look.js. Drags page row T to just below row AFTER, at the same level as AFTER, in one step.
// Reads back the last rows of Main Navigation. Dragging saves immediately. env T, AFTER.
const {T,AFTER}=process.env;
const box=async t=>page.locator(`button[aria-label="Page settings ${t}"]`).evaluate(e=>{let r=e;while(r.parentElement&&r.parentElement.querySelectorAll('button[aria-label^="Page settings "]').length===1)r=r.parentElement;const c=r.getBoundingClientRect();return {x:c.x,y:c.y,h:c.height}});
if(await page.locator(`button[aria-label="Page settings ${T}"]`).count()!==1) return 'ABORT rows '+T;
const s=await box(T), a=await box(AFTER); if(s.y<a.y) return 'ABORT source above target '+JSON.stringify({s,a});
await page.mouse.move(110,s.y+s.h/2); await page.waitForTimeout(300); await page.mouse.down(); await page.waitForTimeout(300);
await page.mouse.move(110,s.y+s.h/2-10,{steps:5}); await page.mouse.move(110,a.y+a.h+4,{steps:40}); await page.waitForTimeout(700); await page.mouse.up();
await page.waitForTimeout(4000);
const order=await page.evaluate(()=>{const m=[...document.querySelectorAll('*')].find(e=>e.children.length===0&&e.textContent.trim()==='Not Linked').getBoundingClientRect().y; return [...document.querySelectorAll('button[aria-label^="Page settings "]')].map(b=>({t:b.getAttribute('aria-label').slice(14),y:b.getBoundingClientRect().y})).filter(r=>r.y<m).map(r=>r.t).slice(-4);});
await page.screenshot({path:cfg.out('nav.png'),scale:'css',clip:{x:0,y:0,width:340,height:1200}});
return 'last in Main Navigation: '+order.join(' | ');
