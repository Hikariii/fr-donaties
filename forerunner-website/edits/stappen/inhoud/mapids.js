// env OLD (old texts by old id), NEW (new texts by old id), OUT: writes NEW keyed by the ids of this copied page, matched on the old text
const r=f=>JSON.parse(fs.readFileSync(f,'utf8')); const o=r(process.env.OLD),n=r(process.env.NEW);
const b=await L.fr().evaluate(()=>[...document.querySelectorAll('main .fe-block')].map(b=>[b.dataset.blockId,(b.querySelector('.sqs-html-content,.ProseMirror')||{textContent:''}).textContent.replace(/\s+/g,'')]));
const m={},miss=[]; for(const k in n){const t=o[k].replace(/<[^>]+>/g,'').replace(/&nbsp;/g,'').replace(/\s+/g,''); const h=b.filter(x=>x[1].slice(0,60)===t.slice(0,60)); if(h.length===1)m[h[0][0]]=n[k]; else miss.push(k+':'+h.length);}
fs.writeFileSync(process.env.OUT,JSON.stringify(m,null,1)); return 'mapped '+Object.keys(m).length+'/'+Object.keys(n).length+' miss '+miss;
