// env PLACEMENT (json), BASE, SLUG, ONLY. Replaces images and sets alt; skips blocks that already show the file.
const {PLACEMENT,BASE,SLUG}=process.env; const only=(process.env.ONLY||'').split(',').filter(Boolean);
if(!L.fr()||!L.fr().url().split(/[?#]/)[0].endsWith('/'+SLUG)) return 'ABORT page';
const out=[]; const t0=Date.now(); const list=JSON.parse(fs.readFileSync(PLACEMENT,'utf8'))[SLUG];
for(const x of list){ if(x.block[0]==='='){const n=x.block.slice(1); const c=await L.fr().evaluate(([n,f])=>[...document.querySelectorAll('main .fe-block')].filter(b=>{const i=b.querySelector('img');const s=i?(i.currentSrc||i.dataset.src||i.src):'';return s.includes('/'+n+'.jpg')||s.includes('/'+f)}).map(b=>b.dataset.blockId),[n,x.file.split('/').pop()]); if(c.length!==1){out.push(x.block+' found '+c.length);continue;} x.block=c[0];} if(only.length&&!only.includes(x.block)) continue; if(Date.now()-t0>95000){out.push('TIME, run again');break;}
 const name=x.file.split('/').pop(); const st=()=>L.fr().evaluate(id=>{const b=document.querySelector(`[data-block-id="${id}"].fe-block`);const i=b&&b.querySelector('img');return b?{m:!!b.closest('main'),src:i?(i.currentSrc||i.dataset.src||i.src):'',alt:i?i.alt:''}:null},x.block);
 const s=await st(); if(!s||!s.m){out.push(x.block+' missing');continue;} if(s.src.includes(name)){out.push(x.block+' already '+s.alt.slice(0,30));continue;}
 try{ const r=await L.replaceImage(x.block,BASE+'/'+x.file,x.alt); await L.sleep(600); await L.blurFor(x.block); const e=await st(); out.push(x.block+(e.src.includes(name)?' ok ':' NOT ')+JSON.stringify(r).slice(0,160)); }
 catch(e){ out.push(x.block+' ERR '+e.message.slice(0,100)); await page.screenshot({path:cfg.out('err.png'),scale:'css'}); await L.blurFor(x.block).catch(()=>{}); }
}
await page.screenshot({path:cfg.out('shot.png'),scale:'css'}); return out.join('\n');
