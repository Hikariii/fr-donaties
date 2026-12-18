// env TITLE, SLUG: selects the page row in the Pages panel and opens the editor.
const {TITLE,SLUG}=process.env;
const b=page.locator(`button[aria-label="Page settings ${TITLE}"]`); if(await b.count()!==1) return 'ABORT rows '+await b.count();
await b.evaluate(e=>e.scrollIntoView({block:'center'})); await page.waitForTimeout(600);
const y=await b.evaluate(e=>{let r=e;while(r.parentElement&&r.parentElement.querySelectorAll('button[aria-label^="Page settings "]').length===1)r=r.parentElement;const c=r.getBoundingClientRect();return c.y+c.height/2});
await page.mouse.click(160,y); await page.waitForTimeout(4000);
const f=page.frames().find(x=>x!==page.mainFrame()&&x.url().includes('/'+SLUG)); if(!f) return 'ABORT frame '+page.frames().map(x=>x.url().slice(0,90)).join('\n');
await page.getByText('Edit',{exact:true}).first().click(); await page.waitForTimeout(6000);
await page.screenshot({path:cfg.out('shot.png'),scale:'css'});
return page.url()+'\n'+page.frames().map(x=>x.url().slice(0,90)).join('\n');
