// Run with --window nav. Nav window: tall viewport, pages panel, list rows with x/y/indent and group headers. No change.
await page.setViewportSize({width:1440,height:2400});
if(!page.url().includes('/config/pages')) await page.goto(cfg.admin+'/config/pages',{waitUntil:'domcontentloaded'});
await page.waitForTimeout(8000);
const rows=await page.evaluate(()=>{const out=[];for(const b of document.querySelectorAll('button[aria-label^="Page settings "]')){let r=b;while(r.parentElement&&r.parentElement.querySelectorAll('button[aria-label^="Page settings "]').length===1)r=r.parentElement;const c=r.getBoundingClientRect();out.push({t:b.getAttribute('aria-label').slice(14),x:Math.round(c.x),y:Math.round(c.y),h:Math.round(c.height),w:Math.round(c.width)});}
const heads=[...document.querySelectorAll('*')].filter(e=>e.children.length===0&&/^(Main Navigation|Not Linked|Footer Navigation|System Pages)$/i.test(e.textContent.trim())).map(e=>({t:e.textContent.trim(),y:Math.round(e.getBoundingClientRect().y)}));return {heads,rows:out};});
await page.screenshot({path:cfg.out('nav.png'),scale:'css',clip:{x:0,y:0,width:340,height:1200}});
return JSON.stringify(rows.heads)+'\n'+rows.rows.filter(r=>r.y<1400).map(r=>`${r.y} x${r.x} h${r.h} ${r.t}`).join('\n');
