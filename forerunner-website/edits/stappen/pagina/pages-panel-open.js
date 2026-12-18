await page.bringToFront();
if(!page.url().includes('/config/pages')) await page.goto(cfg.admin+'/config/pages',{waitUntil:'domcontentloaded'});
await page.waitForTimeout(9000);
const r=await page.evaluate(()=>[...document.querySelectorAll('button[aria-label]')].map(b=>b.getAttribute('aria-label')).filter(l=>/page settings|concept|duplicate/i.test(l)));
await page.screenshot({path:cfg.out('shot.png'),scale:'css'});
return page.url().split('?')[0]+' '+JSON.stringify(await page.evaluate(()=>[innerWidth,innerHeight]))+'\n'+r.join('\n');
