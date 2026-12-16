const fs=require('fs'),assert=require('assert'),a=require('./docs/news.json');
for(const n of a){assert(/^[a-z0-9-]+$/.test(n.id)&&n.source&&/^https:/.test(new URL(n.url).protocol)&&[1,2,3].includes(n.cat)&&fs.existsSync('docs/'+n.art+'.jpg')&&Number.isFinite(Date.parse(n.date)));assert(n.copy.length===3&&n.copy.every(t=>t.length>=4&&t.every(x=>x.trim())))}
for(let k of ['id','url'])assert(new Set(a.map(n=>n[k])).size===a.length)
new Function(fs.readFileSync('docs/index.html','utf8').split('<script>')[1].split('</script>')[0])
console.log(a.length,'articles validated')
