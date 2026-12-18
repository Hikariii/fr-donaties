// env TITLE, SLUG, NEW_TITLE, NEW_SLUG. Sets titles and slug in the settings panel of a DISABLED page.
const {TITLE,SLUG,NEW_TITLE,NEW_SLUG}=process.env; const log=[];
if(await page.locator('[role=dialog]').count()) return 'ABORT dialog open';
const b=page.locator(`button[aria-label="Page settings ${TITLE}"]`); if(await b.count()!==1) return 'ABORT rows '+await b.count();
await b.evaluate(e=>e.scrollIntoView({block:'center'})); await page.waitForTimeout(800);
const y=await b.evaluate(e=>{let r=e;while(r.parentElement&&r.parentElement.querySelectorAll('button[aria-label^="Page settings "]').length===1)r=r.parentElement;const c=r.getBoundingClientRect();return c.y+c.height/2});
await page.mouse.move(150,y); await page.waitForTimeout(500); const q=await b.boundingBox(); await page.mouse.click(q.x+q.width/2,q.y+q.height/2);
const sl=page.locator('input[aria-label="URL Slug"]'); await sl.waitFor({timeout:10000}); await page.waitForTimeout(800);
const s=await sl.inputValue(); if(s!==SLUG) return 'ABORT slug '+s;

const on=await page.evaluate(()=>{const l=[...document.querySelectorAll('[role=dialog] *')].find(e=>e.children.length===0&&e.textContent.trim()==='Enable Page'); let r=l; while(r&&!r.querySelector('input[type=checkbox]')) r=r.parentElement; return r&&r.querySelector('input[type=checkbox]').checked;});
if(on!==false) return 'ABORT page is enabled';
const set=async(l,v)=>{const i=page.locator(`[role=dialog] input[aria-label="${l}"]`); if(await i.count()!==1) return l+' count '+await i.count(); await i.click(); await page.keyboard.press('Meta+A'); await page.keyboard.insertText(v); await page.keyboard.press('Tab'); await page.waitForTimeout(400); return l+' = '+await i.inputValue();};
log.push(await page.evaluate(()=>[...document.querySelectorAll('[role=dialog] input,[role=dialog] textarea')].map(i=>i.getAttribute('aria-label')+':'+i.type).join(' | ')));
for(const [l,v] of [['Page Title',NEW_TITLE],['Navigation Title',NEW_TITLE],['URL Slug',NEW_SLUG]]) if(v) log.push(await set(l,v));
await page.screenshot({path:cfg.out('shot.png'),scale:'css'});
const sv=page.getByText(/^save$/i); let done=false; for(let i=0;i<await sv.count();i++){const k=await sv.nth(i).boundingBox(); if(k&&k.x>290&&k.y<160){await page.mouse.click(k.x+k.width/2,k.y+k.height/2); done=true; break;}}
await page.waitForTimeout(3000); log.push('save '+done+' dialogs '+await page.locator('[role=dialog]').count()); return log.join('\n');
