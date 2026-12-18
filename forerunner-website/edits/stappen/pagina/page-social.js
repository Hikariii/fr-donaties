// env TITLE, SLUG, IMG: social image tab; without IMG only looks
const {TITLE,SLUG}=process.env; const log=[];
if(await page.locator('[role=dialog]').count()) return 'ABORT dialog open';
const b=page.locator(`button[aria-label="Page settings ${TITLE}"]`); if(await b.count()!==1) return 'ABORT rows '+await b.count();
await b.evaluate(e=>e.scrollIntoView({block:'center'})); await page.waitForTimeout(800);
const y=await b.evaluate(e=>{let r=e;while(r.parentElement&&r.parentElement.querySelectorAll('button[aria-label^="Page settings "]').length===1)r=r.parentElement;const c=r.getBoundingClientRect();return c.y+c.height/2});
await page.mouse.move(150,y); await page.waitForTimeout(500); const q=await b.boundingBox(); await page.mouse.click(q.x+q.width/2,q.y+q.height/2);
const sl=page.locator('input[aria-label="URL Slug"]'); await sl.waitFor({timeout:10000}); await page.waitForTimeout(800);
const s=await sl.inputValue(); if(s!==SLUG) return 'ABORT slug '+s;



await page.locator('[role=dialog]').getByText('Social Image',{exact:true}).first().click(); await page.waitForTimeout(1500);
const look=()=>page.evaluate(()=>JSON.stringify({i:[...document.querySelectorAll('[role=dialog] input')].map(i=>i.type+':'+(i.accept||i.getAttribute('aria-label')||'')),b:[...document.querySelectorAll('[role=dialog] button')].map(b=>b.getAttribute('aria-label')||b.textContent.trim()),img:[...document.querySelectorAll('[role=dialog] img')].map(i=>i.src.slice(-90))}));
log.push(await look());
if(process.env.IMG){ const n=process.env.IMG.split('/').pop(); await page.locator('[role=dialog] input[type=file]').first().setInputFiles(process.env.IMG); let ok=false; for(let i=0;i<40&&!ok;i++){await page.waitForTimeout(700); ok=(await look()).includes(n);} log.push('shown '+ok); await page.waitForTimeout(1500);
 const sv=page.getByText(/^save$/i); let done=false; for(let i=0;i<await sv.count();i++){const q=await sv.nth(i).boundingBox(); if(q&&q.x>290&&q.y<160){await page.mouse.click(q.x+q.width/2,q.y+q.height/2);done=true;break;}} await page.waitForTimeout(3000); log.push('save '+done+' dialogs '+await page.locator('[role=dialog]').count()); }
await page.screenshot({path:cfg.out('shot.png'),scale:'css'}); return log.join('\n');
