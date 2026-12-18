// env SECID, MUST (text that must be in it). Deletes one section in main.
const {SECID,MUST}=process.env;
const secs=await L.sections(); const si=secs.findIndex(s=>s.id===SECID); if(si<0) return 'no section';
const info=await L.fr().evaluate(si=>{const s=document.querySelectorAll('section.page-section')[si];return {m:!!s.closest('main'),t:s.innerText.replace(/\s+/g,' ').slice(0,100)}},si);
if(!info.m||!info.t.includes(MUST)) return 'ABORT '+JSON.stringify(info);
await L.selectSection(si); 
const pos=await page.evaluate(()=>[...document.querySelectorAll('button')].filter(b=>/^remove$/i.test(b.textContent.trim())&&getComputedStyle(b).visibility==='visible'&&b.getBoundingClientRect().width>0).map(b=>{const r=b.getBoundingClientRect();return {x:r.left+r.width/2,y:r.top+r.height/2}}).filter(p=>p.y>60&&p.y<690));
const o=await L.off(); const st=await L.fr().evaluate(si=>{const r=document.querySelectorAll('section.page-section')[si].getBoundingClientRect();return [r.top,r.bottom]},si);
const c=pos.filter(p=>p.y-o.y>st[0]&&p.y-o.y<st[1]+60); if(c.length!==1) {await page.screenshot({path:cfg.out('shot.png'),scale:'css'});return 'ABORT remove buttons '+JSON.stringify([pos,st]);}
await page.mouse.click(c[0].x,c[0].y); await L.sleep(1500); const dl=page.locator('[role=dialog],[role=alertdialog]').filter({hasText:'remove this section'}).last(); await dl.getByText('Remove',{exact:true}).click(); await L.sleep(2500); await page.screenshot({path:cfg.out('shot.png'),scale:'css'});
return (await L.sections()).map(s=>s.i+':'+s.id.slice(-4)+':'+s.blocks).join(' ')+' dialogs '+await page.evaluate(()=>[...document.querySelectorAll('[role=dialog],[role=alertdialog]')].map(e=>e.innerText.slice(0,120)).join('|'));
