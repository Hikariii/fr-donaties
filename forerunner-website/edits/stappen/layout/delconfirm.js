const dl=page.locator('[role=dialog],[role=alertdialog]').filter({hasText:'remove this section'}).last(); await dl.getByText('Remove',{exact:true}).click(); await L.sleep(2500);
return (await L.sections()).map(s=>s.i+':'+s.id.slice(-4)+':'+s.blocks).join(' ');
