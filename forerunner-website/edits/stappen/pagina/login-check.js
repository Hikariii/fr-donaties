// Read only: is the owner logged in? Lists rows whose title starts with CONCEPT.
await page.goto(cfg.admin+'/config/pages',{waitUntil:'domcontentloaded'});
await page.waitForTimeout(8000);
const txt = await page.evaluate(()=>document.body.innerText);
let shot='ok'; try { await page.screenshot({path:cfg.out('chk.png'),timeout:15000}); } catch(e){ shot='fail'; }
return page.url()+' | nav='+txt.includes('Main Navigation')+' | concepts='+(txt.match(/CONCEPT – [^\n]+/g)||[]).join(',')+' | shot='+shot;
