const fs = require('node:fs')
const assert = require('node:assert/strict')
const vm = require('node:vm')
const script = fs.readFileSync('snapshot.js','utf8') +
  fs.readFileSync('dashboard.js','utf8').split('function render')[0]
const filtered = vm.runInNewContext(script + '\nfiltered', {
  document:{getElementById:()=>({add(){}})}, Option:class {}
})
assert.equal(filtered('All plans',36).length,36)
assert.equal(filtered('Free',6).length,6)
assert.ok(filtered('Free',6).every(row=>row[1]===0))
for (const [i,row] of filtered('All plans',36).entries()) {
  const tiers = ['Starter','Pro','Enterprise','Free'].map(name=>filtered(name,36)[i])
  for (const k of [1,2]) assert.equal(row[k],tiers.reduce((s,t)=>s+t[k],0))
  assert.equal(row[3],row[2] ? +(row[1]/row[2]).toFixed(2) : null)
}
