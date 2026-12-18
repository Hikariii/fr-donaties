await page.getByText('Close',{exact:true}).first().click(); await page.waitForTimeout(1500);
return 'dialog open: '+await page.locator('[role=dialog]').count();
