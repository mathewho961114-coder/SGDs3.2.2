const assert = require('node:assert/strict');
const {weeklyCauses} = require('../static/causes-filters.js');
const groups = weeklyCauses({source_kind:'WHO_MDB',rows:[
  {cause:'甲',age_values:[2,3,8]}, {cause:'乙',age_values:[4,5,2]}, {cause:'丙',age_values:[0,0,0]}
]});
assert.deepEqual(groups[0].rows,[{cause:'乙',value:9},{cause:'甲',value:5}]);
assert.deepEqual(groups.map(g => g.label), ['0～7 天','7～14 天','14～21 天','21～28 天']);
const zeros=weeklyCauses({source_kind:'JPN_WEEKLY',rows:[{cause:'甲',weekly_values:[1,0,2,0]},{cause:'乙',weekly_values:[0,4,0,0]}]});
assert.deepEqual(zeros[0].rows,[{cause:'甲',value:1}]);
assert.deepEqual(zeros[1].rows,[{cause:'乙',value:4}]);
assert.deepEqual(zeros[3].rows,[]);
assert.equal(groups[1].rows,null);
assert.equal(weeklyCauses({source_kind:'WHO_MDB',rows:[{cause:'甲',age_values:[1,null,3]}]})[0].rows,null);
assert.deepEqual(weeklyCauses({source_kind:'CURATED',unit:'%',rows:[{cause:'早產',age:'0–6 天組內 32.3%；7–27 天組內 19.0%'}]})[0].rows,[{cause:'早產',value:32.3,unit:'%'}]);
console.log('weekly all-causes tests passed');
