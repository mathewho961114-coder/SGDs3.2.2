'use strict';
// Fixed snapshot: IMF WEO October 2025; UN LDC list, December 2025.
const ADVANCED = new Set(['AUS','AUT','BEL','CAN','DNK','FRA','DEU','GRC','ITA','JPN','KOR','TWN','HKG','MAC','GBR','USA']);
const DEVELOPING = new Set(['CHN']);
function developmentGroup(code) {
  if (ADVANCED.has(code)) return 'advanced';
  if (DEVELOPING.has(code)) return 'developing';
  return 'unknown';
}
function weeklyLeaders(data) {
  const result = ['0–未滿 7 天','7–未滿 14 天','14–未滿 21 天','21–未滿 28 天'].map(label => ({label, leaders:null}));
  if (!data || !data.rows || !data.rows.length) return result;
  let values;
  if (data.source_kind === 'CURATED' && data.unit === '%') {
    values = data.rows.map(row => {
      const match = /^0–6 天組內 ([\d.]+)%；7–27 天組內 ([\d.]+)%$/.exec(row.age || '');
      return match ? {cause:row.cause, value:Number(match[1]), unit:'%'} : null;
    });
    if (values.some(row => !row)) return result;
  } else if (['WHO_MDB', 'SC_DPH', 'QFCC_NATURAL'].includes(data.source_kind) && data.unit !== '%') {
    values = data.rows.map(row => ({cause:row.cause, parts:row.age_values}));
    if (values.some(row => !Array.isArray(row.parts) || row.parts.length !== 3 || row.parts.some(n => typeof n !== 'number' || !Number.isFinite(n) || n < 0))) return result;
    values = values.map(row => ({cause:row.cause, value:row.parts[0] + row.parts[1]}));
  } else if (data.source_kind === 'CDC') {
    values = data.rows.map(row => {
      const match = /^0–6 天：([\d.]+)；7–27 天：([\d.]+)$/.exec(row.age || '');
      return match ? {cause:row.cause, value:Number(match[1])} : null;
    });
    if (values.some(row => !row)) return result;
  } else return result;
  const max = Math.max(...values.map(row => row.value));
  if (max > 0) result[0].leaders = values.filter(row => row.value === max);
  return result;
}
if (typeof module !== 'undefined') module.exports = {weeklyLeaders, developmentGroup};
