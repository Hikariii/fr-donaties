// Text and link operations in the open editor page. env OPS = json file (default: ops.json in the work dir) with a list of
// {blk?,old,new} (replace text) or {blk?,word,link,click?} (link a word; click = other text in the same block when a toolbar covers the word).
const ops=JSON.parse(fs.readFileSync(env.OPS||cfg.out('ops.json'),'utf8'));
const F=()=>page.frames().find(x=>x!==page.mainFrame()&&x.url().includes('squarespace.com'));
const log=[];
const find=(o,doSel)=>F().evaluate(([o,doSel])=>{
  const b=o.blk?document.getElementById(o.blk):document.querySelector('main'); if(!b) return {err:'no block'};
  const txt=o.old||o.word; const hits=[];
  for(const p of b.querySelectorAll('p,h1,h2,h3,h4,li')){
    const w=document.createTreeWalker(p,NodeFilter.SHOW_TEXT); let n,full='',ns=[]; while(n=w.nextNode()){ns.push([n,full.length]);full+=n.data;}
    let i=-1; while((i=full.indexOf(txt,i+1))>=0) hits.push({p,ns,i});
  }
  if(hits.length!==1) return {err:'hits '+hits.length};
  const {p,ns,i}=hits[0]; const at=(k,end)=>{const c=ns.filter(([nd,o])=>end?o<k:o<=k).pop(); return [c[0],k-c[1]];};
  const r=document.createRange(); r.setStart(...at(i,false)); r.setEnd(...at(i+txt.length,true));
  if(doSel){const s=getSelection(); s.removeAllRanges(); s.addRange(r); return {sel:s.toString(),ce:!!p.closest('[contenteditable=true]')};}
  p.scrollIntoView({block:'center'}); const q=r.getClientRects()[0]; return {x:q.left+Math.min(q.width/2,60),y:q.top+q.height/2};
},[o,doSel]);
const hdr=()=>page.evaluate(()=>(document.body.innerText.match(/Editing Site \w+|Page · \w+|Post · \w+/)||[])[0]);
for(const o of ops){
  const name=(o.blk||'').slice(-8)+' "'+(o.old||o.word).slice(0,40)+'"';
  await page.keyboard.press('Escape'); await page.waitForTimeout(400); await page.keyboard.press('Escape'); await page.waitForTimeout(400);
  const ck=o.click?{blk:o.blk,word:o.click}:o; let q=await find(o,false); if(!q.err) q=await find(ck,false); if(q.err){log.push(name+': SKIP '+q.err); continue;}
  for(let k=0;k<3;k++){await page.waitForTimeout(700); q=await find(ck,false);}
  const fb=await (await F().frameElement()).boundingBox(); let ce=false;
  for(let k=0;k<3&&!ce;k++){await page.mouse.click(fb.x+q.x,fb.y+q.y); await page.waitForTimeout(1300); ce=await F().evaluate(()=>document.activeElement.isContentEditable);}
  if(!ce){log.push(name+': ABORT not editing '+await hdr()); break;}
  const s=await find(o,true); if(s.sel!==(o.old||o.word)||!s.ce){log.push(name+': ABORT selection '+JSON.stringify(s)); break;}
  await page.waitForTimeout(900);
  if(o.old){ await page.keyboard.insertText(o.new); await page.waitForTimeout(700); }
  else {
    const lb=await page.evaluate(()=>{const b=[...document.querySelectorAll('button,[role=button]')].find(b=>/^link$/i.test(b.getAttribute('aria-label')||'')&&b.getBoundingClientRect().width>0); if(!b) return null; const r=b.getBoundingClientRect(); return {x:r.x+r.width/2,y:r.y+r.height/2};});
    if(!lb){log.push(name+': ABORT no link button'); break;}
    await page.mouse.click(lb.x,lb.y); await page.waitForTimeout(1800);
    const inp=await page.evaluate(()=>{const i=[...document.querySelectorAll('input')].find(i=>/Enter link/.test(i.placeholder||'')&&i.getBoundingClientRect().width>0); if(!i) return null; const r=i.getBoundingClientRect(); return {x:r.x+20,y:r.y+r.height/2};});
    if(!inp){log.push(name+': ABORT no input'); break;}
    await page.mouse.click(inp.x,inp.y); await page.keyboard.press('Meta+A'); await page.keyboard.type(o.link); await page.waitForTimeout(2200);
    const sug=await page.evaluate(t=>{const e=[...document.querySelectorAll('*')].find(e=>e.children.length===0&&e.textContent.trim()===t&&e.getBoundingClientRect().width>0&&!e.closest('input')); if(!e) return null; const r=e.getBoundingClientRect(); return {x:r.x+r.width/2,y:r.y+r.height/2};},o.link);
    if(sug) await page.mouse.click(sug.x,sug.y); else await page.keyboard.press('Enter');
    await page.waitForTimeout(1200); log.push(name+' via '+(sug?'suggestion':'enter'));
  }
  await page.keyboard.press('Escape'); await page.waitForTimeout(500);
  log.push(name+' -> '+await F().evaluate(([o])=>{const b=o.blk?document.getElementById(o.blk):document.querySelector('main'); return o.old? (b.innerText.includes(o.new)?'OK':'NOT FOUND AFTER') : [...b.querySelectorAll('a')].map(a=>a.getAttribute('href')).join(',');},[o])+' | '+await hdr());
}
await page.screenshot({path:cfg.out('shot.png')});
return log.join('\n');
