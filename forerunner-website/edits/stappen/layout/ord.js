// env ID, DIR (Up|Down), N: phone view, order arrow in the block toolbar
const {ID,DIR,N}=process.env; const o=await L.off(); const st=()=>L.fr().evaluate(id=>{const b=document.querySelector(`[data-block-id="${id}"].fe-block`),r=b.getBoundingClientRect(),c=getComputedStyle(b);return {x:r.x,y:r.y,w:r.width,h:r.height,g:c.gridRowStart+'-'+c.gridRowEnd}},ID); const log=[];
for(let i=0;i<+N;i++){ let s=await st(); for(let k=0;k<12&&!(s.y>60&&s.y<330);k++){await page.mouse.move(o.x+200,400);await page.mouse.wheel(0,Math.max(-1200,Math.min(1200,s.y-200)));await L.sleep(700);s=await st();}
 await page.mouse.click(o.x+s.x+s.w-12,o.y+s.y+s.h-14); await L.sleep(900);
 const b=await page.evaluate(()=>[...document.querySelectorAll('button')].filter(b=>b.getBoundingClientRect().width>0&&b.getBoundingClientRect().y>60).map(b=>[b.getAttribute('aria-label')||b.dataset.test||b.textContent.trim(),b.getBoundingClientRect().x+12,b.getBoundingClientRect().y+12]));
 const k=b.find(x=>new RegExp('(move|order|bring|block).*'+DIR,'i').test(x[0])&&!/section/i.test(x[0])); if(!k){await page.screenshot({path:cfg.out('shot.png'),scale:'css'});return 'buttons '+JSON.stringify(b.map(x=>x[0]));} await page.mouse.click(k[1]+5,k[2]+5); await L.sleep(1200); log.push(s.g+' -> '+(await st()).g); }
await page.screenshot({path:cfg.out('shot.png'),scale:'css'}); return log.join('\n');
