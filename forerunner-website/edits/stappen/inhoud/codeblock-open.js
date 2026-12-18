// Selects Code Block ID and opens its editor (block toolbar 'Edit'). Prints the content: CM6 = CodeMirror 6. No change.
const id=process.env.ID; await L.scrollToBlock(id); await L.select(id); await L.sleep(800);
const labels=await page.evaluate(()=>[...document.querySelectorAll('button[aria-label]')].filter(b=>getComputedStyle(b).visibility==='visible'&&b.getBoundingClientRect().width>0&&b.getBoundingClientRect().top>60).map(b=>b.getAttribute('aria-label')));
let opened=false; for(const l of ['Edit','Edit Code','Edit block']) if(labels.includes(l)){await L.blockTool(l); opened=true; break;}
await L.sleep(1500); await page.screenshot({path:cfg.out('shot.png'),scale:'css'});
const ed=await page.evaluate(()=>{const cm=document.querySelector('.CodeMirror'); if(cm&&cm.CodeMirror) return 'CM5:'+cm.CodeMirror.getValue(); const c6=document.querySelector('.cm-content'); if(c6) return 'CM6:'+c6.innerText; const ta=[...document.querySelectorAll('textarea')].filter(t=>t.getBoundingClientRect().width>0).map(t=>t.value); return 'TA:'+ta.join('\n---\n');});
return 'opened '+opened+'\n'+ed.slice(0,3000);
