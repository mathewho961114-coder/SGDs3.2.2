const assert=require('node:assert/strict');
const {weeklyCauses}=require('../static/causes-filters.js');
const groups=weeklyCauses({source_kind:'USA_MORT_WEEKLY',rows:[{cause:'A',weekly_values:[3,2,1,0]}]});
assert.deepEqual(groups.map(g=>g.rows[0]?.value ?? null),[3,2,1,null]);
assert.deepEqual(groups[3].rows,[]);
console.log('US mortality weekly tests passed');
