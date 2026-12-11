const assert = require('node:assert/strict');
const { weeklyLeaders, developmentGroup } = require('../static/causes-filters.js');

assert.equal(developmentGroup('CHN'), 'developing');
assert.equal(developmentGroup('JPN'), 'advanced');
assert.equal(developmentGroup('PRK'), 'unknown');
const weekly = weeklyLeaders({source_kind:'WHO_MDB', rows:[
  {cause:'A', age_values:[3, 5, 9]}, {cause:'B', age_values:[4, 6, 1]}
]});
assert.deepEqual(weekly[0].leaders, [{cause:'B', value:10}]);
assert.equal(weekly[1].leaders, null);
assert.equal(weeklyLeaders({source_kind:'WHO_MDB', rows:[{cause:'A', age_values:[2, null, 3]}]})[0].leaders, null);
assert.equal(weeklyLeaders({source_kind:'CURATED', unit:'%', rows:[{cause:'A', age_values:[2, 4, 5]}]})[0].leaders, null);
assert.deepEqual(weeklyLeaders({source_kind:'CURATED',unit:'%',rows:[{cause:'早產',age:'0–6 天組內 32.3%；7–27 天組內 19.0%'},{cause:'肺炎',age:'0–6 天組內 9.5%；7–27 天組內 17.3%'}]})[0].leaders,[{cause:'早產',value:32.3,unit:'%'}]);
console.log('causes filters tests passed');
