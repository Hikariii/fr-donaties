// env SECID, B (index among the 4 icon buttons: 0 duplicate, 2 up, 3 down), TIMES. Section toolbar action, reports the order
const {SECID,B}=process.env; const log=[];
const ord=async()=>(await L.sections()).map(s=>s.id.slice(-4)).join(' ');
for(let t=0;t<+(process.env.TIMES||1);t++){ const si=(await L.sections()).findIndex(s=>s.id===SECID); if(si<0)return 'none'; await L.selectSection(si); await L.sleep(500);
 const st=await L.fr().evaluate(si=>{const r=document.querySelectorAll('section.page-section')[si].getBoundingClientRect();return [r.top,r.bottom]},si); const o=await L.off();
 const b=await page.evaluate(()=>{const E=[...document.querySelectorAll('button')].filter(b=>/^edit section$/i.test(b.textContent.trim())&&getComputedStyle(b).visibility==='visible'&&b.getBoundingClientRect().width>0);return E.map(e=>{let p=e;while(p&&!/remove/i.test(p.textContent))p=p.parentElement;return {y:e.getBoundingClientRect().y,b:[...p.querySelectorAll('button')].map(x=>{const r=x.getBoundingClientRect();return [x.getAttribute('aria-label')||x.textContent.trim(),r.x+r.width/2,r.y+r.height/2]})}})});
 const c=b.filter(x=>x.y>60&&x.y-o.y>st[0]-20&&x.y-o.y<st[1]+60); if(c.length!==1){await page.screenshot({path:cfg.out('shot.png'),scale:'css'});return 'bar '+JSON.stringify([b,st]);}
 const k=c[0].b.find(x=>x[0]===B); if(!k) return 'no button '+JSON.stringify(c[0].b.map(x=>x[0])); await page.mouse.click(k[1],k[2]); await L.sleep(2500); log.push(k[0]+': '+await ord()); }
await page.screenshot({path:cfg.out('shot.png'),scale:'css'}); return log.join('\n');
