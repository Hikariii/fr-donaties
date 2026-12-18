// Removes the selected section (select it first with secselect-margin.js). env SI (section index), MUST (text that must be in it). Only in <main>.
const si=Number(process.env.SI),MUST=process.env.MUST;
const t=await L.fr().evaluate(si=>{const s=document.querySelectorAll('section.page-section')[si];return s.closest('main')?s.innerText.replace(/\s+/g,' ').slice(0,100):null},si);
if(!t||!t.includes(MUST)) return 'ABORT '+t;
const pos=await page.evaluate(()=>[...document.querySelectorAll('button')].filter(b=>/^remove$/i.test(b.textContent.trim())&&getComputedStyle(b).visibility==='visible'&&b.getBoundingClientRect().width>0).map(b=>{const r=b.getBoundingClientRect();return {x:r.left+r.width/2,y:r.top+r.height/2}}));
if(pos.length!==1) return 'ABORT remove buttons '+pos.length;
await page.mouse.click(pos[0].x,pos[0].y); await L.sleep(1500);
const dl=page.locator('[role=dialog],[role=alertdialog]').filter({hasText:'remove this section'}).last(); await dl.getByText('Remove',{exact:true}).click(); await L.sleep(2500);
await page.screenshot({path:cfg.out('shot.png'),scale:'css'});
return (await L.sections()).map(s=>s.i+':'+s.id.slice(-4)+':'+s.blocks).join(' ');
