// With the Code Block editor open (codeblock-open.js): replaces all content with FILE by a paste event, reads back, compares.
// env FILE, EXPECT (text the current content must contain, e.g. the old iframe id). Old/new content to the work dir. Does not save.
const want=fs.readFileSync(process.env.FILE,'utf8').replace(/\s+$/,'');
const read=()=>page.evaluate(()=>{const c=document.querySelector('.cm-content'); const v=c&&c.cmView&&c.cmView.view; if(v) return v.state.doc.toString(); return c?[...c.querySelectorAll('.cm-line')].map(l=>l.textContent).join('\n'):null;});
const before=await read(); if(before===null) return 'ABORT no editor';
if(!process.env.EXPECT||!before.includes(process.env.EXPECT)) return 'ABORT content does not contain EXPECT: '+before.slice(0,80);
fs.writeFileSync(cfg.out('codeblock-before.html'),before);
await page.locator('.cm-content').click(); await L.sleep(300); await page.keyboard.press('Meta+A'); await L.sleep(200);
await page.evaluate(t=>{const c=document.querySelector('.cm-content'); const dt=new DataTransfer(); dt.setData('text/plain',t); c.dispatchEvent(new ClipboardEvent('paste',{clipboardData:dt,bubbles:true,cancelable:true}));},want);
await L.sleep(1000); const after=(await read()).replace(/\s+$/,'');
fs.writeFileSync(cfg.out('codeblock-after.html'),after);
await page.screenshot({path:cfg.out('shot.png'),scale:'css'});
return after===want?'readback EQUAL ('+after.length+' chars)':'DIFF: got '+after.length+' want '+want.length+'\n'+after.slice(0,400);
