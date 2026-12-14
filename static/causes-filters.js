"use strict";
// Fixed snapshot: IMF WEO October 2025; UN LDC list, December 2025.
const ADVANCED = new Set([
  "AUS",
  "AUT",
  "BEL",
  "CAN",
  "DNK",
  "FRA",
  "DEU",
  "GRC",
  "ITA",
  "JPN",
  "KOR",
  "TWN",
  "HKG",
  "MAC",
  "GBR",
  "USA",
]);
const DEVELOPING = new Set(["CHN"]);
function developmentGroup(code) {
  if (ADVANCED.has(code)) return "advanced";
  if (DEVELOPING.has(code)) return "developing";
  return "unknown";
}
function weeklyCauses(data) {
  const result = ["0～7 天", "7～14 天", "14～21 天", "21～28 天"].map((label) => ({
    label,
    rows: null,
  }));
  if (!data || !Array.isArray(data.rows)) return result;
  if (data.source_kind === "PROVINCIAL_WEEKLY_PARTIAL") {
    if (!Array.isArray(data.weekly_groups) || data.weekly_groups.length !== 4) return result;
    for (let i = 0; i < 4; i++) {
      const rows = data.weekly_groups[i];
      if (
        Array.isArray(rows) &&
        rows.length &&
        rows.every(
          (row) => typeof row.cause === "string" && Number.isInteger(row.value) && row.value >= 0,
        )
      )
        result[i].rows = rows.filter((row) => row.value > 0).sort((a, b) => b.value - a.value);
    }
    return result;
  }
  if (data.source_kind === "CDC_STATE_PARTIAL") {
    if (!Array.isArray(data.weekly_groups) || data.weekly_groups.length !== 4) return result;
    for (let i = 0; i < 4; i++) {
      const rows = data.weekly_groups[i];
      if (
        Array.isArray(rows) &&
        rows.length &&
        rows.every(
          (row) => typeof row.cause === "string" && Number.isInteger(row.value) && row.value >= 10,
        )
      )
        result[i].rows = rows;
    }
    return result;
  }
  if (!data.rows.length) {
    if (
      data.source_kind === "JPN_ESTAT_PREFECTURE" &&
      data.total === 0 &&
      Array.isArray(data.age_rows) &&
      data.age_rows.length === 4 &&
      data.age_rows.every((row) => row.value === 0)
    ) {
      for (const group of result) group.rows = [];
    }
    return result;
  }
  if (["JPN_WEEKLY", "CAN_WEEKLY", "USA_MORT_WEEKLY"].includes(data.source_kind)) {
    if (
      data.rows.some(
        (row) =>
          !Array.isArray(row.weekly_values) ||
          row.weekly_values.length !== 4 ||
          row.weekly_values.some((n) => typeof n !== "number" || !Number.isFinite(n) || n < 0),
      )
    )
      return result;
    for (let i = 0; i < 4; i++)
      result[i].rows = data.rows
        .map((row) => ({ cause: row.cause, value: row.weekly_values[i] }))
        .filter((row) => row.value > 0)
        .sort((a, b) => b.value - a.value);
    return result;
  }
  let values;
  if (data.source_kind === "CURATED" && data.unit === "%") {
    values = data.rows.map((row) => {
      const match = /^0–6 天組內 ([\d.]+)%；7–27 天組內 ([\d.]+)%$/.exec(row.age || "");
      return match ? { cause: row.cause, value: Number(match[1]), unit: "%" } : null;
    });
    if (values.some((row) => !row)) return result;
  } else if (
    ["WHO_MDB", "ONS_EARLY_LATE", "JPN_EARLY_LATE"].includes(data.source_kind) &&
    data.age_format === "early_late" &&
    data.unit !== "%"
  ) {
    values = data.rows.map((row) => ({ cause: row.cause, parts: row.age_values }));
    if (
      values.some(
        (row) =>
          !Array.isArray(row.parts) ||
          row.parts.length !== 2 ||
          row.parts.some((n) => typeof n !== "number" || !Number.isFinite(n) || n < 0),
      )
    )
      return result;
    values = values.map((row) => ({ cause: row.cause, value: row.parts[0] }));
  } else if (
    ["WHO_MDB", "SC_DPH", "QFCC_NATURAL"].includes(data.source_kind) &&
    data.unit !== "%"
  ) {
    values = data.rows.map((row) => ({ cause: row.cause, parts: row.age_values }));
    if (
      values.some(
        (row) =>
          !Array.isArray(row.parts) ||
          row.parts.length !== 3 ||
          row.parts.some((n) => typeof n !== "number" || !Number.isFinite(n) || n < 0),
      )
    )
      return result;
    values = values.map((row) => ({ cause: row.cause, value: row.parts[0] + row.parts[1] }));
  } else if (data.source_kind === "CDC") {
    values = data.rows.map((row) => {
      const match = /^0–6 天：([\d.]+)；7–27 天：([\d.]+)$/.exec(row.age || "");
      return match ? { cause: row.cause, value: Number(match[1]) } : null;
    });
    if (values.some((row) => !row)) return result;
  } else return result;
  result[0].rows = values.filter((row) => row.value > 0).sort((a, b) => b.value - a.value);
  // A confirmed zero all-cause count means there are no deaths from any cause.
  if (
    data.source_kind === "JPN_EARLY_LATE" &&
    Array.isArray(data.age_rows) &&
    data.age_rows.length === 4
  ) {
    for (let i = 1; i < 4; i++) if (data.age_rows[i]?.value === 0) result[i].rows = [];
  }
  return result;
}
function weeklyLeaders(data) {
  return weeklyCauses(data).map((group) => ({
    label: group.label,
    leaders:
      group.rows?.[0]?.value > 0
        ? group.rows.filter((row) => row.value === group.rows[0].value)
        : null,
  }));
}
if (typeof module !== "undefined")
  module.exports = { weeklyLeaders, weeklyCauses, developmentGroup };
