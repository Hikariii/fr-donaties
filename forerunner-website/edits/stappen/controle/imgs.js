// env SLUGS. Scroll to each image in a new tab at 1280 and take element shots
const p=await ctx.newPage(); const c=await ctx.newCDPSession(p); await c.send('Emulation.setDeviceMetricsOverride',{width:1280,height:800,deviceScaleFactor:1,mobile:false}); const out=[]; let n=0;
for(const s of process.env.SLUGS.split(' ')){ await p.goto(cfg.admin+'/'+s+'?noredirect',{waitUntil:'load'}); await p.waitForTimeout(2000);
 const k=await p.locator('main .sqs-block-image').count(); for(let i=0;i<k;i++){const l=p.locator('main .sqs-block-image').nth(i); await l.scrollIntoViewIfNeeded(); await p.waitForTimeout(1300); await l.screenshot({path:cfg.out('i-')+`${String(n++).padStart(2,'0')}.png`,scale:'css'});} out.push(s+' '+k);}
await p.close(); return out.join(' ');
