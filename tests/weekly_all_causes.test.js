const assert = require('node:assert/strict');
const {weeklyCauses} = require('../static/causes-filters.js');
const groups = weeklyCauses({source_kind:'WHO_MDB',rows:[
  {cause:'甲',age_values:[2,3,8]}, {cause:'乙',age_values:[4,5,2]}, {cause:'丙',age_values:[0,0,0]}
]});
assert.deepEqual(groups[0].rows,[{cause:'乙',value:9},{cause:'甲',value:5},{cause:'丙',value:0}]);
assert.equal(groups[1].rows,null);
assert.equal(weeklyCauses({source_kind:'WHO_MDB',rows:[{cause:'甲',age_values:[1,null,3]}]})[0].rows,null);
assert.deepEqual(weeklyCauses({source_kind:'CURATED',unit:'%',rows:[{cause:'早產',age:'0–6 天組內 32.3%；7–27 天組內 19.0%'}]})[0].rows,[{cause:'早產',value:32.3,unit:'%'}]);
console.log('weekly all-causes tests passed');
