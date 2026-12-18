// env K: space separated keys, pressed in order
for(const k of process.env.K.split(' ')){await page.keyboard.press(k);await page.waitForTimeout(350);} await page.screenshot({path:cfg.out('shot.png'),scale:'css'}); return 'ok';
