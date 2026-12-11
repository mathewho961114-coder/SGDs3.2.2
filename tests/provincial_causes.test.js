const assert = require('node:assert/strict');
const data = require('../static/provincial-causes.json');
const {weeklyLeaders} = require('../static/causes-filters.js');
for (const year of ['2022','2023','2024']) {
  const d = data.USA['US-SC'][year];
  assert.equal(d.rows.reduce((n, row) => n + row.value, 0), d.age_totals.reduce((a,b) => a+b, 0));
  for (let i = 0; i < 3; i++) assert.equal(d.rows.reduce((n, row) => n + row.age_values[i], 0), d.age_totals[i]);
  assert.equal(weeklyLeaders(d)[0].leaders[0].value, {2022:62, 2023:64, 2024:59}[year]);
  assert.equal(weeklyLeaders(d)[1].leaders, null);
}
assert.equal(data.USA['US-SC']['2021'], undefined);
assert.equal(Object.keys(data.JPN).length, 47);
for (const entries of Object.values(data.JPN)) {
  const d = entries['2024'];
  assert.equal(d.rows.reduce((n, row) => n + row.value, 0), d.total);
  assert.equal(weeklyLeaders(d)[0].leaders, null);
  const latest = entries['2025'];
  assert.equal(latest.rows.reduce((n, row) => n + row.value, 0), latest.total);
  assert.equal(weeklyLeaders(latest)[0].leaders, null);
}
assert.equal(data.JPN['JP-01']['2024'].total, 33);
assert.equal(data.JPN_NATIONAL['2025'].rows.reduce((n, row) => n + row.value, 0), data.JPN_NATIONAL['2025'].total);
console.log('provincial source data tests passed');
