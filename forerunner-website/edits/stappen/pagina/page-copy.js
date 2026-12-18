// Copies a LIVE page and switches the copy off in one run (proven 2026-12-17). env SRC_TITLE, SRC_SLUG.
// Check afterwards with status.sh that the copy gives 404.
// env SRC_TITLE, SRC_SLUG. Never renames inline: that hit the wrong row once. Duplicates a LIVE page and switches the copy off in one run.
const {SRC_TITLE,SRC_SLUG}=process.env; const log=[]; const T=()=>new Date().toISOString().slice(11,19);
if(await page.locator('[role=dialog]').count()) return 'ABORT dialog already open';
const gear=async t=>{const b=page.locator(`button[aria-label="Page settings ${t}"]`); if(await b.count()!==1) throw new Error('rows for '+t+': '+await b.count());
 await b.evaluate(e=>e.scrollIntoView({block:'center'})); await page.waitForTimeout(600);
 const y=await b.evaluate(e=>{let r=e;while(r.parentElement&&r.parentElement.querySelectorAll('button[aria-label^="Page settings "]').length===1)r=r.parentElement;const c=r.getBoundingClientRect();return c.y+c.height/2});
 await page.mouse.move(150,y); await page.waitForTimeout(400); const q=await b.boundingBox(); await page.mouse.click(q.x+q.width/2,q.y+q.height/2);
 await page.locator('input[aria-label="URL Slug"]').waitFor({timeout:10000}); await page.waitForTimeout(500);};
const slug=()=>page.locator('input[aria-label="URL Slug"]').inputValue();
const en=page.locator('[role=dialog] input[type=checkbox]').nth(1);
if(await page.locator(`button[aria-label="Page settings ${SRC_TITLE} (Copy)"]`).count()) return 'ABORT a (Copy) row exists';
await gear(SRC_TITLE); if(await slug()!==SRC_SLUG) return 'ABORT source slug '+await slug();
log.push(T()+' source ok, enabled='+await en.isChecked());
const d=page.getByText(/^duplicate page$/i).first(); await d.scrollIntoViewIfNeeded(); await d.click(); 
const dl=page.locator('[role=dialog],[role=alertdialog]').filter({hasText:'create a copy of this page'}).last(); await dl.waitFor({timeout:8000});
await dl.getByText('Confirm',{exact:true}).click(); log.push(T()+' confirmed');
let v=''; for(let i=0;i<80;i++){v=await page.evaluate(()=>document.activeElement.tagName==='INPUT'?document.activeElement.value:''); if(/\(Copy\)\s*$/.test(v))break; await page.waitForTimeout(250);}
if(!/\(Copy\)\s*$/.test(v)){await page.screenshot({path:cfg.out('shot.png'),scale:'css'}); return log.join('\n')+'\nABORT no name field: copy may be LIVE';}
const ct=SRC_TITLE+' (Copy)'; await page.keyboard.press('Enter'); log.push(T()+' name field left unchanged');
await page.locator(`button[aria-label="Page settings ${ct}"]`).waitFor({state:'attached',timeout:10000}); await page.waitForTimeout(700);
await gear(ct); const s=await slug(); if(s===SRC_SLUG||!s.startsWith(SRC_SLUG+'-')) return log.join('\n')+'\nABORT wrong page, slug '+s+': copy may be LIVE';
log.push(T()+' copy slug='+s+' enabled='+await en.isChecked());
const t=await page.evaluate(()=>{const l=[...document.querySelectorAll('[role=dialog] *')].find(e=>e.children.length===0&&e.textContent.trim()==='Enable Page'); let r=l; while(r&&!r.querySelector('input[type=checkbox]')) r=r.parentElement; if(!r||r.querySelectorAll('input[type=checkbox]').length!==1) return null; const i=r.querySelector('input[type=checkbox]'); i.setAttribute('data-en','1'); const c=r.getBoundingClientRect(); return {on:i.checked,x:c.right-14,y:c.y+c.height/2};});
if(!t) return log.join('\n')+'\nABORT no switch: copy may be LIVE';
if(t.on){await page.mouse.click(t.x,t.y); await page.waitForTimeout(600); if(await page.locator('[data-en="1"]').isChecked()) return log.join('\n')+'\nABORT switch did not move: copy is LIVE';
 const b=page.getByText(/^save$/i); let ok=false; for(let i=0;i<await b.count();i++){const q=await b.nth(i).boundingBox(); if(q&&q.x>290&&q.y<160){await page.mouse.click(q.x+q.width/2,q.y+q.height/2); ok=true; break;}} log.push(T()+' switched off, save '+ok);}
await page.waitForTimeout(2500); await page.screenshot({path:cfg.out('shot.png'),scale:'css'});
return log.join('\n');
