// env ID: select a block and click its pencil
const id=process.env.ID; await L.blurFor(id); await L.pick(id);
const g=await L.geom(id); const b=await page.evaluate(()=>[...document.querySelectorAll('button')].filter(b=>/^edit/i.test(b.getAttribute('aria-label')||'')&&getComputedStyle(b).visibility==='visible').map(b=>{const r=b.getBoundingClientRect();return [b.getAttribute('aria-label'),Math.round(r.left+r.width/2),Math.round(r.top+r.height/2)]}));
const c=b.find(x=>x[0]==='Edit'&&Math.abs(x[2]-(g.br.t-38))<60)||['',g.br.l+27,g.br.t-38]; await page.mouse.click(c[1],c[2]); await L.sleep(2500);
await page.screenshot({path:cfg.out('shot.png'),scale:'css'}); return JSON.stringify([b,g.br]);
