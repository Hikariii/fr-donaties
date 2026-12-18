// env WANT = block ids (or last 4+ chars) in the wanted phone order for ONE section. Bubble blocks up with the order arrow until it matches.
const o=await L.off(); const want=process.env.WANT.split(' '); const log=[];
const cur=()=>L.fr().evaluate(w=>{const all=[...document.querySelectorAll('main .fe-block')];return w.map(x=>{const b=all.find(b=>b.dataset.blockId.startsWith(x)||b.dataset.blockId.endsWith(x));return {w:x,id:b.dataset.blockId,r:+getComputedStyle(b).gridRowStart}}).sort((a,b)=>a.r-b.r)},want);
const st=id=>L.fr().evaluate(id=>{const r=document.querySelector(`[data-block-id="${id}"].fe-block`).getBoundingClientRect();return {x:r.x,y:r.y,w:r.width,h:r.height}},id);
for(let step=0;step<30;step++){ const c=await cur(); const i=want.findIndex((w,i)=>c[i].w!==w); if(i<0){log.push('ORDER OK');break;} const b=c.find(x=>x.w===want[i]); let done=false;
 for(let t=0;t<4&&!done;t++){ let s=await st(b.id); for(let k=0;k<12&&!(s.y>50&&s.y<300);k++){await page.mouse.move(o.x+200,400);await page.mouse.wheel(0,Math.max(-1200,Math.min(1200,s.y-170)));await L.sleep(600);s=await st(b.id);}
  await page.mouse.click(o.x+s.x+(t%2?12:s.w-12),o.y+s.y+Math.min(s.h-12,s.h*(t<2?.9:.5),460)); await L.sleep(800);
  const k=await page.evaluate(()=>{const B=[...document.querySelectorAll('button')].filter(b=>{const r=b.getBoundingClientRect();return r.width>0&&r.y>60&&r.x>900&&!/section/i.test(b.getAttribute('aria-label')||'')});const u=B.find(x=>/up/i.test(x.getAttribute('aria-label')||x.dataset.test||''));if(!u)return null;const r=u.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]});
  if(!k) continue; const r0=b.r; await page.mouse.click(...k); await L.sleep(1100); const n=(await cur()).find(x=>x.w===b.w); if(n.r<r0){done=true;log.push(b.w.slice(0,4)+' '+r0+'>'+n.r);} }
 if(!done){log.push('STUCK '+b.w);break;} }
await page.screenshot({path:cfg.out('shot.png'),scale:'css'}); return log.join(' ')+' | '+(await cur()).map(x=>x.w.slice(0,4)+':'+x.r).join(' ');
