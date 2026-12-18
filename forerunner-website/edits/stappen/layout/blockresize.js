// OPS="id:s:line id:n:line ..." : drag the s/n handle of a block to a target grid line (phone or desktop view), verify each
const f=L.fr(); const log=[]; const fb=await page.locator('iframe').first().boundingBox();
const st=id=>f.evaluate(id=>{const b=document.querySelector(`[data-block-id="${id}"].fe-block`)||[...document.querySelectorAll(".fe-block")].find(x=>x.className.includes(id)||(x.dataset.blockId||"").endsWith(id));const r=b.getBoundingClientRect(),c=getComputedStyle(b),g=getComputedStyle(b.closest('.fluid-engine')); const rows=g.gridTemplateRows.split(' ').map(parseFloat),gap=parseFloat(g.rowGap)||0; return {t:r.top,b:r.bottom,x:r.left,w:r.width,rs:+c.gridRowStart,re:+c.gridRowEnd,rows,gap}},id);
for(const op of process.env.OPS.split(' ')){ const [id,dir,tl]=op.split(':'); const T=+tl; let ok=false,s;
 for(let k=0;k<8&&!ok;k++){ s=await st(id); const cur=dir=='s'?s.re:s.rs; if(cur===T){ok=true;break;}
  // scroll so that edge is in view
  const edge=()=>dir=='s'?s.b:s.t; const up=T<cur; for(let j=0;j<15;j++){s=await st(id); const e=edge(); const lo=up?460:80,hi=up?590:230; if(e>=lo&&e<=hi)break; await page.mouse.move(fb.x+200,400); await page.mouse.wheel(0,Math.max(-1200,Math.min(1200,e-(up?540:140)))); await page.waitForTimeout(600); }
  // select the block by clicking a visible point inside it
  const h=f.locator(`[data-test="fluid-engine-resize-${dir}"]`); const near=async()=>{if(!await h.count())return null; const q=await h.first().boundingBox({timeout:1500}).catch(()=>null);return q&&Math.abs(q.y+17-fb.y-edge())<20?q:null;};
  if(!await near()){ const y=dir=='s'?Math.max(s.b-25,s.t+12):s.t+25; await page.mouse.click(fb.x+s.x+s.w-12,fb.y+Math.min(y,s.b-6)); await page.waitForTimeout(900); s=await st(id);} 
  const q=await near(); if(!q){log.push(op+' no handle '+edge());break;}
  let d=0; const line=(n)=>{let y=0;for(let i=0;i<n-1;i++)y+=(s.rows[i]??24)+s.gap;return y;}; d=line(T)-line(cur); d=Math.max(-430,Math.min(430,d));
  const X=q.x+q.width/2,Y=q.y+q.height/2; await page.mouse.move(X,Y); await page.waitForTimeout(250); await page.mouse.down(); for(let i=1;i<=14;i++){await page.mouse.move(X,Y+d*i/14); await page.waitForTimeout(35);} await page.waitForTimeout(300); await page.mouse.up(); await page.waitForTimeout(800); }
 s=await st(id); log.push(op+' -> '+s.rs+'/'+s.re+(ok?' ok':' ??')); if(!ok&&process.env.STOP!=='0')break; }
await page.screenshot({path:cfg.out('shot.png'),scale:'css'}); return log.join('\n');
