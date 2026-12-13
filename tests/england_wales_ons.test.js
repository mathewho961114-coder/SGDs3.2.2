'use strict';
const assert = require('node:assert/strict');
const {weeklyCauses} = require('../static/causes-filters.js');
const data = require('../WHO新生兒資料-39.json');
assert.equal(data.province_code, 'GB-ENG-WLS');
assert.deepEqual(data.records['2024'].age_rows.map(r => r.value), [1378,380]);
assert.equal(Object.keys(data.records).length, 7);
for (const entry of Object.values(data.records)) {
  const totals = entry.age_rows.map(r => r.value);
  assert.deepEqual([0,1].map(i => entry.rows.reduce((sum,r) => sum + r.age_values[i],0)),totals);
  const groups = weeklyCauses(entry);
  assert.equal(groups[0].rows.reduce((sum,r) => sum + r.value,0),totals[0]);
  assert.equal(groups[1].rows,null);
  assert.equal(groups[2].rows,null);
  assert.equal(groups[3].rows,null);
}
