'use strict';
const assert = require('node:assert/strict');
const {weeklyCauses} = require('../static/causes-filters.js');
const states = require('../static/cdc-state-partial.json').USA;

const recent = weeklyCauses(states['US-AL']['2018']);
assert.equal(recent[0].rows.find(row => row.cause.startsWith('P00-P96 ')).value, 141);
assert.equal(recent[1].rows.find(row => row.cause.startsWith('P00-P96 ')).value, 18);
assert.equal(recent[2].rows, null);
const historical = weeklyCauses(states['US-AL']['2005']);
assert.ok(historical[0].rows.length);
assert.deepEqual(historical.slice(1).map(group => group.rows), [null, null, null]);
for (const years of Object.values(states)) for (const item of Object.values(years)) {
  for (const group of item.weekly_groups) for (const row of group || []) {
    assert.ok(Number.isInteger(row.value) && row.value >= 10);
  }
}
const invalid = weeklyCauses({source_kind:'CDC_STATE_PARTIAL',rows:[],weekly_groups:[[{cause:'x',value:9}],null,null,null]});
assert.equal(invalid[0].rows, null);
console.log('CDC state partial data tests passed');
