// env SQ_PATH (e.g. /posts/some-post), LINKS (optional, comma list of href parts to report). Opens any page or post in the editor.
const path=process.env.SQ_PATH;
await page.setViewportSize({width:1440,height:900});
await page.goto(cfg.admin+path,{waitUntil:'domcontentloaded'}); await page.waitForTimeout(9000);
await page.getByRole('button',{name:'Edit',exact:true}).first().click(); await page.waitForTimeout(9000);
const f=page.frames().find(x=>x!==page.mainFrame()&&x.url().includes('squarespace.com'+path));
if(!f) return 'no frame '+page.url();
const sel=(env.LINKS||'').split(',').filter(Boolean).map(h=>`a[href*="${h}"]`).join(',');
const out=!sel?[]:await f.evaluate(sel=>[...document.querySelectorAll(sel)].map(a=>({h:a.getAttribute('href'),t:a.innerText.trim(),cls:a.className.slice(0,60),blk:(a.closest('[id^=block-]')||{}).id,par:a.parentElement.tagName})),sel);
await page.screenshot({path:cfg.out('shot.png')});
return page.url()+' '+await page.evaluate(()=>(document.body.innerText.match(/Page · \w+|Post · \w+|Editing [^\n]+/)||[])[0])+'\n'+JSON.stringify(out,null,1);
