// CONCEPT page save (page must be DISABLED). env SLUG, HEAD (part of the page title in the editor header).
// Refuses on: wrong slug, other sections outside <main> than the global footer, title not in header, page enabled. Never clicks PUBLISH.
const {SLUG,HEAD}=process.env;
const chk=async()=>({url:L.fr()&&L.fr().url().split(/[?#]/)[0].split('/').pop(), foot:await L.fr().evaluate(()=>[...document.querySelectorAll('section.page-section')].filter(s=>!s.closest('main')).map(s=>s.getAttribute('data-section-id')).join()), head:await page.evaluate(H=>[...document.querySelectorAll('*')].filter(e=>e.children.length===0&&e.getBoundingClientRect().top<50&&e.textContent.includes(H)).map(e=>e.textContent.trim()).join(),HEAD), dis:await page.evaluate(()=>[...document.querySelectorAll('*')].some(e=>e.children.length===0&&e.getBoundingClientRect().top<50&&/Disabled/.test(e.textContent)))});
const c=await chk(); if(c.url!==SLUG||c.foot!==cfg.footerSectionId||!c.head.includes(HEAD)||!c.dis) return 'REFUSED '+JSON.stringify(c);
const b=page.getByText('Save',{exact:true}).first(); const q=await b.boundingBox(); if(!q||q.y>50||q.x<90||q.x>170) return 'REFUSED save button '+JSON.stringify(q);
await page.mouse.click(q.x+q.width/2,q.y+q.height/2); await L.sleep(5000);
await page.screenshot({path:cfg.out('save.png'),scale:'css',clip:{x:0,y:0,width:1426,height:60}});
return 'saved '+JSON.stringify(c);
