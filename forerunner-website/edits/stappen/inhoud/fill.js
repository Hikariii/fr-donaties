// env SPEC (json blockId->html), SLUG, ONLY (optional, comma list). Replaces text blocks and reads them back (text AND link targets).
// A spec value that starts with a link followed by ' |' is treated as a link row: editing starts on the separator, not on a link.
const SLUG=process.env.SLUG;
if(!L.fr()||!L.fr().url().split(/[?#]/)[0].endsWith('/'+SLUG)) return 'ABORT wrong page '+(L.fr()&&L.fr().url());
const spec=JSON.parse(fs.readFileSync(process.env.SPEC,'utf8')); const only=(process.env.ONLY||'').split(',').filter(Boolean); const out=[];
// link rows: click the empty space below the text, or the separator, instead of a link
const rowText=async(id,html)=>{ await L.scrollToBlock(id); const o=await L.off(); let f=false;
 for(let k=0;k<4&&!f;k++){const r=await L.fr().evaluate(id=>{const p=document.querySelector(`[data-block-id="${id}"].fe-block p`);const w=document.createTreeWalker(p,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){const i=n.textContent.indexOf('|');if(i>=0&&!n.parentElement.closest('a')){const g=document.createRange();g.setStart(n,i);g.setEnd(n,i+1);const r=g.getBoundingClientRect();return {x:r.left+r.width/2,y:r.top+r.height/2}}}return null},id); if(!r) throw new Error('no separator'); await page.mouse.click(r.x+o.x,r.y+o.y); await L.sleep(900); f=await L.fr().evaluate(id=>!!document.querySelector(`[data-block-id="${id}"].fe-block .ProseMirror-focused`),id);}
 if(!f) throw new Error('row not focused'); await page.keyboard.press('Meta+A'); await L.sleep(300); await L.pasteIn(id,html); await L.sleep(800); };
const plain=h=>L.fr().evaluate(h=>{const d=document.createElement('div');d.innerHTML=h;return [...d.children].map(c=>c.textContent.replace(/\s+/g,' ').trim()).join('|')+' LINKS '+[...d.querySelectorAll('a')].map(a=>a.getAttribute('href')).join(' ')},h);
for(const [id,html] of Object.entries(spec)){ if(only.length&&!only.includes(id)) continue;
 const ok=await L.fr().evaluate(id=>{const b=document.querySelector(`[data-block-id="${id}"].fe-block`);return b&&!!b.closest('main')},id); if(!ok){out.push(id+' MISSING or not in main');continue;}
 const get=()=>L.fr().evaluate(id=>{const e=document.querySelector(`[data-block-id="${id}"].fe-block`);const r=e.querySelector('.ProseMirror')||e.querySelector('.sqs-html-content');return [...r.children].map(c=>c.textContent.replace(/\s+/g,' ').trim()).filter(Boolean).join('|')+' LINKS '+[...new Map([...r.querySelectorAll('a')].map(a=>[a.textContent+a.getAttribute('href'),a.getAttribute('href')])).values()].join(' ')},id);
 const want=await plain(html);
 for(let k=0;k<3;k++){ if(await get()===want) break; try{ if(/^<p><a [^>]*>[^<]*<\/a>\s*\|/.test(html)) await rowText(id,html); else await L.replaceText(id,html);}catch(e){out.push(id+' '+e.message.slice(0,80));} await page.keyboard.press('Escape'); await L.sleep(400); await page.keyboard.press('Escape'); await L.sleep(400);}
 const g=await get(); out.push(id+(g===want?' ok':' DIFF '+g.slice(0,160)));
}
await page.screenshot({path:cfg.out('shot.png'),scale:'css'}); return out.join('\n');
