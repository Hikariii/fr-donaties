// env TITLE, SLUG, STITLE, SDESC: sets SEO title and description, saves, reads back.
const {TITLE,SLUG,STITLE,SDESC}=process.env; const log=[];
if(await page.locator('[role=dialog]').count()) return 'ABORT dialog open';
const b=page.locator(`button[aria-label="Page settings ${TITLE}"]`); if(await b.count()!==1) return 'ABORT rows '+await b.count();
await b.evaluate(e=>e.scrollIntoView({block:'center'})); await page.waitForTimeout(800);
const y=await b.evaluate(e=>{let r=e;while(r.parentElement&&r.parentElement.querySelectorAll('button[aria-label^="Page settings "]').length===1)r=r.parentElement;const c=r.getBoundingClientRect();return c.y+c.height/2});
await page.mouse.move(150,y); await page.waitForTimeout(500); const q=await b.boundingBox(); await page.mouse.click(q.x+q.width/2,q.y+q.height/2);
const sl=page.locator('input[aria-label="URL Slug"]'); await sl.waitFor({timeout:10000}); await page.waitForTimeout(800);
const s=await sl.inputValue(); if(s!==SLUG) return 'ABORT slug '+s;



await page.locator('[role=dialog]').getByText('SEO',{exact:true}).first().click(); await page.waitForTimeout(1200);
for(const [l,v] of [['SEO Title (Optional)',STITLE],['SEO Description (Optional)',SDESC]]){ const i=page.locator(`[role=dialog] textarea[aria-label="${l}"]`).first(); await i.scrollIntoViewIfNeeded(); await i.click(); await page.keyboard.press('Meta+A'); await page.keyboard.insertText(v); await page.keyboard.press('Tab'); await page.waitForTimeout(400); log.push(l+' '+((await i.inputValue())===v?'ok':'DIFF '+await i.inputValue())); }
// Older panels have a Save button; the current one saves on CLOSE (seen 2026-12-18). Click whichever is there.
let how='none'; for(const re of [/^save$/i,/^close$/i]){ const sv=page.getByText(re); for(let i=0;i<await sv.count();i++){const q=await sv.nth(i).boundingBox(); if(q&&q.x>290&&q.y<160){await page.mouse.click(q.x+q.width/2,q.y+q.height/2); how=String(re); break;}} if(how!=='none') break; }
await page.waitForTimeout(3000); log.push('closed via '+how+', dialogs '+await page.locator('[role=dialog]').count());
// read back from the page itself (Squarespace adds " — <site name>" to the title)
const p=await ctx.newPage(); await p.goto(cfg.admin+'/'+SLUG+'?noredirect',{waitUntil:'domcontentloaded'});
const [t,d]=await p.evaluate(()=>[document.title,document.querySelector('meta[name=description]')?.content||'']); await p.close();
log.push('title '+(t.startsWith(STITLE)?'ok':'DIFF '+t)); log.push('description '+(d===SDESC?'ok':'DIFF '+d));
return log.join('\n');
