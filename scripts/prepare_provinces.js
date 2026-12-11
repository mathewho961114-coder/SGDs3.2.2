// Extract first-level subdivisions from the downloaded ODbL source.
const fs = require('node:fs');
const input = JSON.parse(fs.readFileSync('各國資料整合.json', 'utf8')).datasets.administrative_divisions;
const codes = {AU:'AUS',AT:'AUT',BE:'BEL',CA:'CAN',DK:'DNK',FR:'FRA',DE:'DEU',GR:'GRC',IT:'ITA',JP:'JPN',KP:'PRK',KR:'KOR',CN:'CHN',TW:'TWN',HK:'HKG',MO:'MAC',GB:'GBR',US:'USA'};
const output = {};
for (const row of input) {
  if (!codes[row.country_code] || String(row.level) !== '1') continue;
  const key = codes[row.country_code];
  (output[key] ||= []).push({id:row.iso3166_2 || String(row.id), name:row.translations?.['zh-CN'] || row.native || row.name});
}
fs.writeFileSync('static/provinces.json', JSON.stringify(output));
