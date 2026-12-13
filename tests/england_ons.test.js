'use strict';
const assert = require('node:assert/strict');
const {weeklyCauses} = require('../static/causes-filters.js');
const data = require('../WHO新生兒資料-38.json');
for (const [year, expected] of Object.entries({'2021':[1296,337], '2022':[1326,359], '2023':[1326,362], '2024':[1313,366]})) {
  const entry = data.records[year];
  assert.deepEqual(entry.age_rows.map(r=>r.value), expected);
  assert.deepEqual([0,1].map(i=>entry.rows.reduce((sum,r)=>sum+r.age_values[i],0)), expected);
  const groups = weeklyCauses(entry);
  assert.equal(groups[0].rows.reduce((sum,r)=>sum+r.value,0), expected[0]);
  assert.equal(groups[1].rows, null);
  assert.equal(groups[2].rows, null);
  assert.equal(groups[3].rows, null);
}
