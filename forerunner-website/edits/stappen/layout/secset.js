// env SECID: opens section settings and shows the panel
const si=(await L.sections()).findIndex(s=>s.id===process.env.SECID); if(si<0) return 'none';
await L.selectSection(si); const b=await page.evaluate(()=>[...document.querySelectorAll('button')].filter(b=>/^edit section$/i.test(b.textContent.trim())&&getComputedStyle(b).visibility==='visible').map(b=>{const r=b.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]}).filter(p=>p[1]>60&&p[1]<690));
const o=await L.off(); const st=await L.fr().evaluate(si=>{const r=document.querySelectorAll('section.page-section')[si].getBoundingClientRect();return [r.top,r.bottom]},si);
const c=b.filter(p=>p[1]-o.y>st[0]&&p[1]-o.y<st[1]+60); if(c.length!==1) return 'buttons '+JSON.stringify([b,st]); await page.mouse.click(...c[0]); await L.sleep(2000); await page.screenshot({path:cfg.out('shot.png'),scale:'css'}); return 'open';
