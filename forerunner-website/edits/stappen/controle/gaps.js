// env SLUGS, W: empty vertical gaps >= 60px inside each section of main
const out=[]; for(const s of process.env.SLUGS.split(' ')){const p=await ctx.newPage(); const c=await ctx.newCDPSession(p); const w=+(process.env.W||390);
await c.send('Emulation.setDeviceMetricsOverride',{width:w,height:900,deviceScaleFactor:1,mobile:w<500});
await p.goto(cfg.admin+'/'+s+'?noredirect',{waitUntil:'load'}); await p.waitForTimeout(2000);
out.push('## '+s+' '+w); out.push(...await p.evaluate(()=>{const r=[];document.querySelectorAll('main > article section, main section.page-section').forEach((sec,i)=>{const sb=sec.getBoundingClientRect();const bl=[...sec.querySelectorAll('.fe-block')].map(b=>{const q=b.getBoundingClientRect();const inner=b.querySelector('.sqs-block-content, .sqs-html-content, img')||b;const k=[...b.querySelectorAll('h1,h2,h3,p,img,a.sqs-block-button-element,iframe')].map(e=>e.getBoundingClientRect()).filter(x=>x.height>0);const top=k.length?Math.min(...k.map(x=>x.top)):q.top,bot=k.length?Math.max(...k.map(x=>x.bottom)):q.bottom;return {id:b.id.replace('block-',''),t:(b.innerText||'IMG').trim().slice(0,30).replace(/\n/g,' '),top:top+scrollY,bot:bot+scrollY,ft:q.top+scrollY,fb:q.bottom+scrollY,row:getComputedStyle(b).gridArea}}).sort((a,b)=>a.top-b.top);
 let y=sb.top+scrollY; const d=sec.dataset.sectionId||''; let L=[];
 for(const b of bl){ if(b.top-y>=60) L.push(`gap ${Math.round(b.top-y)} before "${b.t}" (${b.id.slice(-6)} ${b.row})`); y=Math.max(y,b.bot);} const e=sb.bottom+scrollY-y; if(e>=60) L.push(`gap ${Math.round(e)} at section end`);
 r.push(`sec ${i} ${d.slice(-4)} h${Math.round(sb.height)}: `+(L.join(' | ')||'-'));});return r;})); await p.close();}
return out.join('\n');
