// section settings for short classic sections: click right of the heading
const id=process.env.SECID;
const r=()=>L.fr().evaluate(id=>{const r=document.querySelector(`section[data-section-id="${id}"]`).getBoundingClientRect();return [r.top,r.bottom]},id);
for(let k=0;k<10;k++){const [t]=await r(); if(t>60&&t<250)break; await page.mouse.move(700,400); await page.mouse.wheel(0,Math.max(-1200,Math.min(1200,t-150))); await L.sleep(900);}
const o=await L.off(); const [t,b]=await r(); await page.mouse.click(20,(t+b)/2+o.y); await L.sleep(1200);
const st=await page.evaluate(()=>[...document.querySelectorAll('button')].filter(b=>/^edit section$/i.test(b.textContent.trim())&&getComputedStyle(b).visibility==='visible').map(b=>{const r=b.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]}).filter(p=>p[1]>60&&p[1]<690));
const c=st.filter(p=>p[1]>t+o.y-80&&p[1]<b+o.y+60); if(c.length!==1){await page.screenshot({path:cfg.out('shot.png'),scale:'css'});return JSON.stringify([st,t,b]);} await page.mouse.click(...c[0]); await L.sleep(2000); await page.screenshot({path:cfg.out('shot.png'),scale:'css'}); return 'open';
