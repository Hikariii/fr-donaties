// env OLD, HTML: replaces a text block outside Fluid Engine, found by its exact text.
const {OLD,HTML}=process.env;
const find=()=>L.fr().evaluate(t=>{const e=[...document.querySelectorAll('main h1,main h2,main h3,main p')].find(e=>e.textContent.trim()===t);if(!e)return null;const r=e.getBoundingClientRect();return {x:r.left+30,y:r.top+r.height/2,cy:r.top}},OLD);
if(!await find()) return 'not found';
await L.scrollUntil(t=>[...document.querySelectorAll('main h1,main h2,main h3,main p')].find(e=>e.textContent.trim()===t).getBoundingClientRect().top,OLD,200,480);
const o=await L.off(); for(let k=0;k<4;k++){const r=await find(); await page.mouse.click(r.x+o.x,r.y+o.y); await L.sleep(900); if(await L.fr().evaluate(t=>{const p=document.querySelector('.ProseMirror-focused');return !!p&&p.textContent.trim()===t},OLD)) break; if(k===3){await page.screenshot({path:cfg.out('shot.png'),scale:'css'});return 'no focus';}}
await page.keyboard.press('Meta+A'); await L.sleep(300); const r=await L.pasteFocused(HTML); await L.sleep(800); const t=await L.fr().evaluate(()=>document.querySelector('.ProseMirror-focused')?.innerHTML.slice(0,200)); await page.keyboard.press('Escape'); await L.sleep(300); await page.keyboard.press('Escape');
await page.screenshot({path:cfg.out('shot.png'),scale:'css'}); return r+' '+t;
