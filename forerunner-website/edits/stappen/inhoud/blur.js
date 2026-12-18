await L.blurFor(process.env.ID); await L.sleep(500); await page.screenshot({path:cfg.out('shot.png'),scale:'css'}); return 'ok';
