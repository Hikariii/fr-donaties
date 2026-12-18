// reload the whole admin page and reopen the editor of the selected page. env SLUG
await page.reload({waitUntil:'domcontentloaded'}); await page.waitForTimeout(9000); await page.screenshot({path:cfg.out('shot.png'),scale:'css'});
return page.url()+' '+page.frames().map(f=>f.url()).filter(u=>/forerunner|squarespace\.com/.test(u)).join(' , ').slice(0,300);
