// env TITLE, SLUG: prints all fields of SEO, Social Image and Advanced. Read only.
const {TITLE,SLUG}=process.env; const log=[];
if(await page.locator('[role=dialog]').count()) return 'ABORT dialog open';
const b=page.locator(`button[aria-label="Page settings ${TITLE}"]`); if(await b.count()!==1) return 'ABORT rows '+await b.count();
await b.evaluate(e=>e.scrollIntoView({block:'center'})); await page.waitForTimeout(800);
const y=await b.evaluate(e=>{let r=e;while(r.parentElement&&r.parentElement.querySelectorAll('button[aria-label^="Page settings "]').length===1)r=r.parentElement;const c=r.getBoundingClientRect();return c.y+c.height/2});
await page.mouse.move(150,y); await page.waitForTimeout(500); const q=await b.boundingBox(); await page.mouse.click(q.x+q.width/2,q.y+q.height/2);
const sl=page.locator('input[aria-label="URL Slug"]'); await sl.waitFor({timeout:10000}); await page.waitForTimeout(800);
const s=await sl.inputValue(); if(s!==SLUG) return 'ABORT slug '+s;


for(const tab of ['SEO','Social Image','Advanced']){ await page.locator('[role=dialog]').getByText(tab,{exact:true}).first().click(); await page.waitForTimeout(1500);
 log.push('## '+tab+' '+await page.evaluate(()=>JSON.stringify({f:[...document.querySelectorAll('[role=dialog] input,[role=dialog] textarea')].filter(i=>i.type!=='button').map(i=>(i.getAttribute('aria-label')||i.name||i.id||i.placeholder)+':'+i.type+'='+(i.type==='checkbox'?i.checked:i.value)),img:[...document.querySelectorAll('[role=dialog] img,[role=dialog] [style*=background-image]')].map(i=>(i.src||i.style.backgroundImage).slice(-90)),t:document.querySelector('[role=dialog]').innerText.replace(/\s+/g,' ').slice(60,700)})));
 await page.screenshot({path:cfg.out(`tab-${tab.replace(/\s/g,'')}.png`),scale:'css'}); }
await page.locator('[role=dialog]').getByText('Close',{exact:true}).first().click().catch(()=>{}); await page.waitForTimeout(1200); return log.join('\n');
