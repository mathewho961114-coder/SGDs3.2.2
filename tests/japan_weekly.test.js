const assert = require('node:assert/strict');
const {weeklyCauses} = require('../static/causes-filters.js');
const input = {source_kind:'JPN_WEEKLY', rows:[
  {cause:'甲',weekly_values:[2,3,0,1]}, {cause:'乙',weekly_values:[4,0,2,3]}
]};
const groups = weeklyCauses(input);
assert.deepEqual(groups.map(g => g.rows.reduce((n,r) => n + r.value,0)),[6,3,2,4]);
assert.equal(groups[3].rows[0].cause,'乙');
assert.equal(weeklyCauses({source_kind:'JPN_WEEKLY',rows:[{cause:'甲',weekly_values:[2,3,null,1]}]})[2].rows,null);
console.log('Japanese weekly causes tests passed');
