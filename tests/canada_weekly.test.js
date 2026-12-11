const assert = require('node:assert/strict');
const {weeklyCauses} = require('../static/causes-filters.js');
const groups = weeklyCauses({source_kind:'CAN_WEEKLY', rows:[{cause:'A',weekly_values:[22,8,6,2]},{cause:'B',weekly_values:[2,1,0,1]}]});
assert.deepEqual(groups.map(g => g.rows.reduce((n,r) => n+r.value,0)), [24,9,6,3]);
assert.equal(weeklyCauses({source_kind:'CAN_WEEKLY',rows:[{cause:'A',weekly_values:[1,2,null,4]}]})[0].rows,null);
console.log('Canada weekly causes tests passed');
