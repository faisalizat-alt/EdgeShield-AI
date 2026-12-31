const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const fields={cut:{value:98},filter:{value:'any'},group:{value:-1,innerHTML:''}}
const c=vm.createContext({document:{getElementById:id=>fields[id]??={}}})
const run=code=>vm.runInContext(code,c)
run(fs.readFileSync(__dirname+'/index.html','utf8').split('<script>')[1].split('</script>')[0])
assert.equal(run('rows.length'),1440)
for(const [name,fn] of [['model','ai'],['rule','r=>r.rule']]){
 const s=run('D.results.'+name)
 assert.deepEqual(Array.from(run('counts('+fn+')')).slice(0,3),[s.detected,s.missed,s.false])
}
assert.equal(run('csv().split("\\n").length'),1441)
fields.next.onclick();assert.equal(run('page'),1)
fields.prev.onclick();assert.equal(run('page'),0)
fields.list.onclick({target:{dataset:{index:'2'}}})
assert.ok(run('chosen===view[2]'))
for(const cut of [90,96,98,99.9,100]){
 fields.cut.value=cut;fields.cut.oninput()
 for(const f of ['any','diff','ai','fixed','miss','all']){
  fields.filter.value=f
  for(let i=-1;i<5;i++){
   fields.group.value=i;fields.group.onchange()
   assert.ok(run('view.every(r=>matches(r)&&('+i+'===-1||r.y==='+i+'))'))
   assert.ok(!/NaN|undefined/.test(fields.detail.innerHTML+fields.list.innerHTML))
  }
 }
}
fields.reset.onclick()
assert.equal(run('view.length'),104+56-32)
console.log('Python totals, CSV, pagination, selection, reset and 180 filter settings passed.')
