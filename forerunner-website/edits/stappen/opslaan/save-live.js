// LIVE page save. Only for a live page the owner named in the edit strategy. env SLUG, HEAD (exact page title in the header).
// Refuses on: wrong slug, other sections outside <main> than the global footer, title not exact, page disabled. Never clicks PUBLISH.
const {SLUG,HEAD}=process.env;
const chk=async()=>({url:L.fr()&&L.fr().url().split(/[?#]/)[0].split('/').pop(), foot:await L.fr().evaluate(()=>[...document.querySelectorAll('section.page-section')].filter(s=>!s.closest('main')).map(s=>s.getAttribute('data-section-id')).join()), head:await page.evaluate(H=>[...document.querySelectorAll('*')].filter(e=>e.children.length===0&&e.getBoundingClientRect().top<50&&e.textContent.includes(H)).map(e=>e.textContent.trim()).join(),HEAD), dis:await page.evaluate(()=>[...document.querySelectorAll('*')].some(e=>e.children.length===0&&e.getBoundingClientRect().top<50&&/Disabled/.test(e.textContent)))});
const c=await chk(); if(c.url!==SLUG||c.foot!==cfg.footerSectionId||!c.head.split(",").includes(HEAD)||c.dis) return 'REFUSED '+JSON.stringify(c);
const bs=page.getByText('Save',{exact:true}); let q=null; for(let i=0;i<await bs.count();i++){const r=await bs.nth(i).boundingBox(); if(r&&r.y<50&&r.x<170){q=r;break;}} if(!q||q.y>50||q.x<90||q.x>170) return 'REFUSED save button '+JSON.stringify(q);
await page.mouse.click(q.x+q.width/2,q.y+q.height/2); await L.sleep(5000);
await page.screenshot({path:cfg.out('save.png'),scale:'css',clip:{x:0,y:0,width:1426,height:60}});
return 'saved '+JSON.stringify(c);
