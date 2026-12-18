// env TITLE, SLUG. Switches one page off after checking its slug.
const {TITLE,SLUG}=process.env; const log=[];
if(await page.locator('[role=dialog]').count()) return 'ABORT dialog open';
const b=page.locator(`button[aria-label="Page settings ${TITLE}"]`); if(await b.count()!==1) return 'ABORT rows '+await b.count();
await b.evaluate(e=>e.scrollIntoView({block:'center'})); await page.waitForTimeout(800);
const y=await b.evaluate(e=>{let r=e;while(r.parentElement&&r.parentElement.querySelectorAll('button[aria-label^="Page settings "]').length===1)r=r.parentElement;const c=r.getBoundingClientRect();return c.y+c.height/2});
await page.mouse.move(150,y); await page.waitForTimeout(500); const q=await b.boundingBox(); await page.mouse.click(q.x+q.width/2,q.y+q.height/2);
const sl=page.locator('input[aria-label="URL Slug"]'); await sl.waitFor({timeout:10000}); await page.waitForTimeout(800);
const s=await sl.inputValue(); if(s!==SLUG) return 'ABORT slug '+s;
const t=await page.evaluate(()=>{const l=[...document.querySelectorAll('[role=dialog] *')].find(e=>e.children.length===0&&e.textContent.trim()==='Enable Page'); if(!l) return null; let r=l; while(r&&!r.querySelector('input[type=checkbox]')) r=r.parentElement; if(r.querySelectorAll('input[type=checkbox]').length!==1) return {err:'many'}; const i=r.querySelector('input[type=checkbox]'); i.setAttribute('data-en','1'); const c=r.getBoundingClientRect(); return {on:i.checked,x:c.right-14,y:c.y+c.height/2};});
log.push(JSON.stringify(t)); if(!t||t.err) return log.join('\n')+'\nABORT switch'; if(!t.on) return log.join('\n')+'\nalready off';
await page.mouse.click(t.x,t.y); await page.waitForTimeout(700);
const on=await page.locator('[data-en="1"]').isChecked().catch(()=>null); log.push('switch now '+on);
await page.screenshot({path:cfg.out('shot.png'),scale:'css'}); if(on!==false) return log.join('\n')+'\nABORT not switched, nothing saved';
const sv=page.getByText(/^save$/i); let done=false; for(let i=0;i<await sv.count();i++){const k=await sv.nth(i).boundingBox(); if(k&&k.x>290&&k.y<160){await page.mouse.click(k.x+k.width/2,k.y+k.height/2); done=true; break;}}
log.push('save '+done); await page.waitForTimeout(3000); await page.screenshot({path:cfg.out('shot.png'),scale:'css'}); return log.join('\n');
