// env SLUG, SI, C1, C2, FROM (row line): re-measure the text blocks of one column (start col C1) from row FROM down,
// give each exactly the rows its text needs, and close the stack up (moves with the arrow keys). Desktop only.
if(!L.fr().url().split(/[?#]/)[0].endsWith('/'+env.SLUG)) return 'ABORT wrong page';
if((await L.fr().evaluate(()=>innerWidth))<800) return 'ABORT phone view';
const si=+env.SI,C1=+env.C1,C2=+env.C2; let r=+env.FROM;
const esc=async()=>{await page.keyboard.press('Escape');await L.sleep(300);await page.keyboard.press('Escape');await L.sleep(300);};
const area=async(id)=>(await L.geom(id)).area.split('/').map(x=>parseInt(x));
const moveTo=async(id,r,c)=>{let [a1,b1]=await area(id);let last='',same=0;for(let t=0;t<400&&(a1!==r||b1!==c);t++){if(same>=2){await esc();await L.select(id);same=0;}await page.keyboard.press(a1<r?'ArrowDown':a1>r?'ArrowUp':b1<c?'ArrowRight':'ArrowLeft');await L.sleep(250);[a1,b1]=await area(id);const now=a1+'/'+b1;same=now===last?same+1:0;last=now;}return a1===r&&b1===c;};
const info=await L.fr().evaluate(([si,C1,F])=>{const s=document.querySelectorAll('section.page-section')[si];const fe=s.querySelector('.fluid-engine');const cs=getComputedStyle(fe);
 const pitch=Math.min(...cs.gridTemplateRows.split(' ').map(parseFloat))+parseFloat(cs.rowGap);
 return {pitch,gap:parseFloat(cs.rowGap),bl:[...s.querySelectorAll('.fe-block')].map(b=>{const a=getComputedStyle(b).gridArea.split('/').map(x=>parseInt(x));const c=b.querySelector('.sqs-html-content');if(!c||b.querySelector('img'))return null;const rr=c.getBoundingClientRect();let h=0;for(const e of c.children){const q=e.getBoundingClientRect();h=Math.max(h,q.bottom-rr.top);}return {id:b.dataset.blockId,r1:a[0],c1:a[1],r2:a[2],h:Math.ceil(h)}}).filter(x=>x&&x.c1===C1&&x.r1>=F).sort((a,b)=>a.r1-b.r1)}},[si,C1,r]);
const out=[];
for(const b of info.bl){ const k=Math.max(1,Math.ceil((b.h+info.gap)/info.pitch-0.05)); if(b.r1===r&&b.r2===r+k){r+=k;continue;}
 await esc(); await L.scrollToBlock(b.id); await L.select(b.id);
 if(b.r1!==r){ if(!(await moveTo(b.id,r,C1))) {out.push(b.id+' NOT MOVED');break;} }
 await L.select(b.id); await L.setRect(b.id,r,C1,r+k,C2); const a=await area(b.id); out.push(b.id.slice(-6)+' '+b.r1+'->'+a.join('/')+' k='+k); r=Math.max(r+k,a[2]); }
await esc(); return out.join('\n')+'\nnext row '+r;
