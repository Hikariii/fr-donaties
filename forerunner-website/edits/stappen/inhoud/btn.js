const {ID,TEXT,URL_}=process.env;
const r=await L.setButton(ID,TEXT,URL_,false); await page.screenshot({path:cfg.out('shot.png'),scale:'css'});
return JSON.stringify(r)+' '+await L.fr().evaluate(id=>{const a=document.querySelector(`[data-block-id="${id}"] a`);return a&&a.textContent.trim()+' -> '+a.getAttribute('href')},ID);
