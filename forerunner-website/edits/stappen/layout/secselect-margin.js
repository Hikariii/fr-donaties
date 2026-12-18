// Select section SI by clicking its left margin (outside any block). No change to the page.
const si=Number(process.env.SI); await L.scrollToSection(si); const o=await L.off();
const r=await L.fr().evaluate(si=>{const s=document.querySelectorAll('section.page-section')[si].getBoundingClientRect();return {t:s.top,b:s.bottom}},si);
const y=Math.max(r.t,75)+Math.min(40,(r.b-Math.max(r.t,75))/2);
await page.mouse.click(o.x+20,o.y+y); await L.sleep(1200);
await page.screenshot({path:cfg.out('shot.png'),scale:'css'});
const rm=await page.evaluate(()=>[...document.querySelectorAll('button')].filter(b=>/^remove$/i.test(b.textContent.trim())&&getComputedStyle(b).visibility==='visible'&&b.getBoundingClientRect().width>0).length);
return JSON.stringify({r,y,o,removeButtons:rm});
