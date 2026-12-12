const assert = require('node:assert/strict');
const {weeklyCauses}=require('../static/causes-filters.js');
const data={source_kind:'WHO_MDB',age_format:'early_late',rows:[
  {cause:'甲',age_values:[7,9]}, {cause:'乙',age_values:[2,1]}
]};
const groups=weeklyCauses(data);
assert.deepEqual(groups[0].rows,[{cause:'甲',value:7},{cause:'乙',value:2}]);
assert.equal(groups[1].rows,null);
assert.equal(groups[2].rows,null);
assert.equal(groups[3].rows,null);
assert.equal(weeklyCauses({...data,rows:[{cause:'甲',age_values:[null,2]}]})[0].rows,null);
console.log('WHO early and late neonatal groups pass');
