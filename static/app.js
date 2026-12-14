"use strict";
// 前端只負責畫面與互動；資料、統計、排名、CSV 都由 server.py 的 API 提供。

const $ = (id) => document.getElementById(id);
const state = {
  meta: null, // 伺服器提供的地區與年份資訊
  sel: new Set(), // 趨勢圖或資料表選取的地區
  from: 0,
  to: 0,
  tab: "chart",
  asc: false,
  rankYear: 0,
  recCode: "", // 國家與年份
  recYear: "",
  weekIndex: 0,
};
state.births = {};
state.provinces = {};
state.provincialCauses = {};
const cache = new Map(); // 資料是靜態的，同一個網址只抓一次
let token = 0; // 避免快速切換時舊回應蓋掉新畫面

async function getJSON(url) {
  if (!cache.has(url)) {
    const r = await fetch(url);
    if (!r.ok) throw new Error("HTTP " + r.status);
    cache.set(url, await r.json());
  }
  return cache.get(url);
}

const fmt = (v) => (v == null ? "—" : v.toFixed(2));
const regions = () => state.meta.regions;
const visible = () => regions().filter((r) => state.sel.has(r.name));
const query = () =>
  `codes=${visible()
    .map((r) => r.code)
    .join(",")}&from=${state.from}&to=${state.to}`;
const chartWidth = () => Math.max(280, Math.round(($("view").clientWidth || 760) - 32));
const color = (name) =>
  `hsl(${(regions().findIndex((r) => r.name === name) * 137.5 + 200) % 360 | 0} 62% 45%)`;

function provincialReferenceHTML(code, province) {
  const periods = state.provincialCauses[code]?.[province]?._periods || [];
  return periods
    .map((d) => {
      const table = d.rows
        .map(
          (row) =>
            `<tr><td>${escapeHTML(row.cause)}</td><td>${escapeHTML(row.age_values[0])}</td><td>${escapeHTML(row.age_values[1])}</td><td>${escapeHTML(row.age_values[2])}</td><td>${escapeHTML(row.value)}</td></tr>`,
        )
        .join("");
      const cards = weeklyLeaders(d)
        .map(
          (group) =>
            `<article class="week-card"><h4>${escapeHTML(group.label)}</h4>${group.leaders ? group.leaders.map((row) => `<p>${escapeHTML(row.cause)}：<strong>${escapeHTML(row.value)} 人</strong></p>`).join("") : "<p>資料不足，無法確認主要死因及死亡人數。</p>"}</article>`,
        )
        .join("");
      return `<section class="age-unavailable"><h3>跨年參考：${escapeHTML(d.period)}</h3><p>${escapeHTML(d.source_note)}</p><div class="tbl"><table><thead><tr><th>自然死因類別</th><th>未滿 1 天</th><th>1–6 天</th><th>7–27 天</th><th>0–27 天</th></tr></thead><tbody>${table}</tbody></table></div><h4>各日齡組主要自然死因</h4><div class="week-grid">${cards}</div><p class="note">資料僅有 7–27 天合計，不能拆分後三週。</p></section>`;
    })
    .join("");
}

// ── 左側地區下拉選單 ─────────────────────────────
function drawList() {
  const q = $("q").value.trim();
  const n = state.sel.size;
  $("ddt").textContent = n
    ? n <= 2
      ? [...state.sel].join("、")
      : `已選 ${n} 個國家／地區（共 ${regions().length}）`
    : "請選擇國家／地區";
  $("clist").innerHTML =
    regions()
      .filter((r) => !q || r.name.includes(q) || r.code.toLowerCase().includes(q.toLowerCase()))
      .map((r) => {
        const tag = !r.has
          ? '<small style="color:var(--muted)">（無資料）</small>'
          : r.source
            ? `<small style="color:var(--muted)">（${r.source}）</small>`
            : "";
        const on = state.sel.has(r.name);
        return (
          `<label><input type="checkbox" value="${r.name}" ${on ? "checked" : ""}>` +
          `<span class="sw" style="background:${on ? color(r.name) : "#9db4be"}"></span>${r.name} ${tag}</label>`
        );
      })
      .join("") || '<div class="empty">沒有符合的結果</div>';
}

// ── 主畫面 ───────────────────────────────────────
async function render() {
  const my = ++token;
  document
    .querySelectorAll("[data-tab]")
    .forEach((b) => b.setAttribute("aria-selected", b.dataset.tab === state.tab));
  document
    .querySelector(".wrap")
    .classList.toggle("detail-mode", state.tab === "official" || state.tab === "causes");
  document.querySelector(".wrap").classList.toggle("causes-mode", state.tab === "causes");
  document.querySelector(".wrap").classList.toggle("rank-mode", state.tab === "rank");
  document.querySelector(".wrap").classList.toggle("single-year-mode", state.tab === "rank");
  const view = $("view");
  if ((state.tab === "chart" || state.tab === "table") && !state.sel.size) {
    view.innerHTML =
      '<div class="empty">請先從左側「國家／地區」下拉選單勾選要查詢的國家／地區。</div>';
    return;
  }
  try {
    let html,
      after = () => {};
    if (state.tab === "causes") {
      if (!state.recCode || !state.recYear) {
        view.innerHTML = '<div class="empty">請先在左側選擇國家／地區及年份。</div>';
        return;
      }
      view.innerHTML = '<div class="empty" role="status">正在查詢死因資料…</div>';
      const province = $("province").value;
      let d;
      if (province) {
        d = state.provincialCauses[state.recCode]?.[province]?.[state.recYear] || {
          status: "ok",
          rows: [],
          source_kind: "PROVINCE",
          source_note: "目前尚未接入此省份及年份的死因資料；不以全國數值代替。",
          age_note: "此省份及年份尚無可核實的日齡死因資料。",
          source_links: [],
        };
      } else {
        const response = await fetch(
          `/api/causes?code=${encodeURIComponent(state.recCode)}&year=${encodeURIComponent(state.recYear)}`,
        );
        if (!response.ok) throw new Error("HTTP " + response.status);
        d = await response.json();
      }
      if (my !== token) return;
      $("rec-ci").textContent = "死因及日齡資料顯示於右側。";
      $("rec-source-note").textContent = "新生兒死亡率與死因為不同指標，請參考右側資料來源。";
      const name = regions().find((r) => r.code === state.recCode)?.name || state.recCode;
      const unit = d.unit === "%" ? "%" : "人";
      const content =
        d.source_kind === "PROVINCIAL_WEEKLY_PARTIAL"
          ? "<p>以上為已公開的部分第一週死因，不能用來計算完整死因比例；子類已包含在總類中，請勿重複加總。</p>"
          : d.source_kind === "CDC_STATE_PARTIAL"
            ? "<p>以上僅為 CDC 可公開的部分紀錄，不能作為完整死因比例或總數。</p>"
            : d.status !== "ok"
              ? '<p role="alert">WHO 資料暫時無法連線，請稍後再試。</p>'
              : !d.rows.length
                ? d.source_kind === "JPN_ESTAT_PREFECTURE" && d.total === 0
                  ? "<p>官方統計顯示所選地區與年份的 0–27 天新生兒死亡人數為零。</p>"
                  : "<p>目前沒有取得所選地區與年份的 0–27 天死因資料；缺資料不代表死亡人數為零。</p>"
                : causesPieHTML(d.rows, "死亡原因", unit);
      const isCDC = d.source_kind === "CDC";
      const isMDB = d.source_kind === "WHO_MDB";
      const sourceNote =
        d.source_note ||
        (isCDC
          ? "美國 CDC 2023 年出生與嬰兒死亡連結檔的加權人數，四捨五入可能使合計略有差異。"
          : isMDB
            ? "資料源自 WHO Mortality Database，各國通報死亡登記；死因分類及分析由本系統整理，並非 WHO 的分析。來源限制為非商業用途。各地登記完整度與編碼方式可能不同。"
            : "WHO 模型估計，範圍為出生後 0–27 天；部分地區及年份可能無資料。");
      const ageNote =
        d.age_note ||
        (isCDC
          ? "表格列出各死因在 0–6 天及 7–27 天的加權人數；資料未提供逐日明細，無法計算實際平均日齡及最小、最大日齡。"
          : isMDB
            ? "表格列出各死因在出生當天、1–6 天、7–27 天的登記人數。分組資料無法計算實際平均日齡及最小、最大日齡。"
            : "目前資料沒有逐日死亡人數，因此無法計算平均或極值，也無法繪製天數分布圓餅圖。");
      const ageRows =
        d.age_rows ||
        (isMDB
          ? ["出生當天", "出生後 1–6 天", "出生後 7–27 天"].map((cause, i) => ({
              cause,
              value: d.age_totals[i],
            }))
          : []);
      const ageChart = ageRows.length
        ? causesPieHTML(ageRows, "出生後天數區間", d.age_unit || "人")
        : "";
      const estimate = d.neonatal_total_estimate;
      const estimateNote = estimate
        ? `<p class="note">WHO 估計的 0–27 天新生兒死亡總人數：${escapeHTML(estimate.value)} 人${estimate.low != null && estimate.high != null ? `（不確定區間 ${escapeHTML(estimate.low)}–${escapeHTML(estimate.high)} 人）` : ""}。這是模型估計，與上方死因登記資料來源和口徑可能不同，不能直接相加，也未提供逐週死因。</p>`
        : "";
      const links = [
        ...(d.source_links || []),
        ...(d.source
          ? [
              {
                url: d.source,
                title: isCDC
                  ? "CDC 原始資料"
                  : isMDB
                    ? "WHO Mortality Database 原始資料與使用條件"
                    : "原始資料來源",
              },
            ]
          : []),
        ...(!province && estimate
          ? [
              { url: estimate.source, title: "WHO 新生兒死亡總人數指標說明" },
              { url: estimate.api, title: "WHO 新生兒死亡總人數 API" },
            ]
          : []),
        ...(province
          ? (state.provincialCauses[state.recCode]?.[province]?._periods || []).map((item) => ({
              url: item.source,
              title: "跨年參考資料：" + item.period,
            }))
          : []),
      ];
      const seenLinks = new Set();
      const validLinks = links.filter((link) => {
        if (!link?.url || !/^https?:\/\//i.test(link.url) || seenLinks.has(link.url)) return false;
        seenLinks.add(link.url);
        return true;
      });
      const linkBox = `<section class="age-unavailable"><h3>連結</h3>${validLinks.length ? `<ul>${validLinks.map((link) => `<li><a href="${escapeHTML(link.url)}" target="_blank" rel="noopener noreferrer">${escapeHTML(link.title || "資料來源")}</a></li>`).join("")}</ul>` : "<p>目前沒有提供此資料的來源連結。</p>"}</section>`;
      const groups = weeklyCauses(d);
      const place = province ? `${name}・${$("province").selectedOptions[0].textContent}` : name;
      view.innerHTML = `<h2>${escapeHTML(place)}・${escapeHTML(state.recYear)} 新生兒死亡原因</h2><p class="note">${escapeHTML(sourceNote)}</p><h3>死亡原因分布</h3>${weeklySectionHTML(groups)}${content}<section class="age-unavailable"><h3>出生後天數分布</h3><p>${escapeHTML(ageNote)}</p>${ageChart}${!province ? estimateNote : ""}</section>${province ? provincialReferenceHTML(state.recCode, province) : ""}${linkBox}`;
      bindWeeklyButtons(view, groups);
      animateVisibleHeadings(view);
      return;
    } else if (state.tab === "official") {
      view.innerHTML = '<div class="empty" role="status">正在載入官方資料…</div>';
      markDetailContextLoading();
      const url =
        state.recCode && state.recYear
          ? `/api/official?code=${encodeURIComponent(state.recCode)}&year=${state.recYear}`
          : "/api/official";
      const d = await getJSON(url);
      if (my !== token) return;
      view.innerHTML = officialConditionsHTML(d);
      updateDetailContext(d);
      animateVisibleHeadings(view);
      return;
    } else if (state.tab === "chart") {
      const d = await getJSON("/api/series?" + query());
      html = chartHTML(d);
      after = () => bindTip(d);
    } else if (state.tab === "rank") {
      const d = await getJSON("/api/rank?year=" + state.rankYear);
      html = rankHTML(d);
    } else {
      const d = await getJSON("/api/series?" + query());
      html = tableHTML(d);
    }
    if (my !== token) return;
    view.innerHTML = html;
    after();
    animateVisibleHeadings(view);
  } catch (e) {
    if (my === token) {
      if ((state.tab === "official" || state.tab === "causes") && $("rec-source-note")) {
        $("rec-rate").textContent = "—";
        $("rec-ci").textContent = "目前無法讀取所選年份";
        $("rec-target").textContent = "SDG 2030 參考值：12 / 1,000";
        $("rec-source-note").textContent =
          `無法取得資料：${e.message}。請確認 server.py 正在執行。`;
        view.innerHTML = `<div class="empty err" role="alert">無法載入資料：${escapeHTML(e.message)}。請確認 server.py 正在執行，並重新選擇國家或年份重試。</div>`;
      } else {
        view.innerHTML = `<div class="empty err">無法取得資料：${escapeHTML(e.message)}。請確認 server.py 正在執行。</div>`;
      }
    }
  }
}

function weeklySectionHTML(groups) {
  const selected = groups[state.weekIndex];
  const buttons = groups
    .map(
      (group, i) =>
        `<button type="button" class="btn week-tab" role="tab" data-week="${i}" aria-selected="${i === state.weekIndex}" aria-controls="weekly-panel">${escapeHTML(group.label)}</button>`,
    )
    .join("");
  let contents;
  if (selected.rows === null) contents = "<p>資料不足，無法確認此日齡組的死因及死亡人數。</p>";
  else if (!selected.rows.length) contents = "<p>此日齡組沒有已提供且大於零的死因紀錄。</p>";
  else
    contents = `<div class="weekly-list" tabindex="0" aria-label="${escapeHTML(selected.label)}死因列表"><table><thead><tr><th scope="col">死亡原因</th><th scope="col">${selected.rows[0].unit === "%" ? "組內比例" : "死亡新生兒人數"}</th></tr></thead><tbody>${selected.rows.map((row) => `<tr><td>${escapeHTML(row.cause)}</td><td>${escapeHTML(row.value)} ${row.unit === "%" ? "%（人數未提供）" : "人"}</td></tr>`).join("")}</tbody></table></div>`;
  return `<section class="weekly-section"><div class="week-tabs" role="tablist" aria-label="出生後日齡分組">${buttons}</div><p class="note">各組包含起始日，不含結束日；例如 0～7 天為 0–6 天。沒有逐週資料時不推算。</p><div id="weekly-panel" role="tabpanel">${contents}</div></section>`;
}

function bindWeeklyButtons(view, groups) {
  const chooseWeek = (index) => {
    state.weekIndex = index;
    view.querySelector(".weekly-section").outerHTML = weeklySectionHTML(groups);
    bindWeeklyButtons(view, groups);
    view.querySelector(`[data-week="${state.weekIndex}"]`).focus();
  };
  view.querySelectorAll("[data-week]").forEach((button) => {
    button.onclick = () => chooseWeek(Number(button.dataset.week));
    button.onkeydown = (event) => {
      let next = Number(button.dataset.week);
      if (event.key === "ArrowRight") next = (next + 1) % groups.length;
      else if (event.key === "ArrowLeft") next = (next + groups.length - 1) % groups.length;
      else if (event.key === "Home") next = 0;
      else if (event.key === "End") next = groups.length - 1;
      else return;
      event.preventDefault();
      chooseWeek(next);
    };
  });
}

function causesPieHTML(rows, label = "死亡原因", unit = "人") {
  const values = rows
    .filter((row) => Number.isFinite(row.value) && row.value > 0)
    .slice()
    .sort((a, b) => b.value - a.value);
  const total = values.reduce((sum, row) => sum + row.value, 0);
  if (!total) return "<p>回傳的估計人數合計為零，無法計算比例。</p>";
  const colors = [
    "#167c80",
    "#e9a552",
    "#6a83b9",
    "#da7b73",
    "#8caa78",
    "#a17cb1",
    "#d4bf66",
    "#579ab3",
    "#bb6b37",
    "#53669d",
    "#679b50",
    "#b34c7f",
    "#7b8860",
    "#9c6b58",
    "#657385",
    "#9f943a",
  ];
  let position = 0;
  const slices = values
    .map((row, index) => {
      const start = position;
      position += (row.value / total) * 2 * Math.PI;
      const detail =
        unit === "%"
          ? `${row.cause}：${row.value}%`
          : `${row.cause}：${row.value} ${unit}（${((row.value / total) * 100).toFixed(1)}%）`;
      const attrs = `fill="${colors[index % colors.length]}" tabindex="0" role="img" aria-label="${escapeHTML(detail)}"`;
      if (values.length === 1)
        return `<circle cx="100" cy="100" r="100" ${attrs}><title>${escapeHTML(detail)}</title></circle>`;
      const point = (angle) =>
        `${(100 + 100 * Math.sin(angle)).toFixed(5)} ${(100 - 100 * Math.cos(angle)).toFixed(5)}`;
      const large = position - start > Math.PI ? 1 : 0;
      return `<path d="M 100 100 L ${point(start)} A 100 100 0 ${large} 1 ${point(position)} Z" ${attrs}><title>${escapeHTML(detail)}</title></path>`;
    })
    .join("");
  const legend = values
    .map(
      (row, index) =>
        `<li><span class="pie-swatch" style="background:${colors[index % colors.length]}"></span><span>${escapeHTML(row.cause)}</span><strong>${unit === "%" ? escapeHTML(row.value) : ((row.value / total) * 100).toFixed(1)}%</strong><span>${unit === "%" ? "" : `${escapeHTML(row.value)} ${escapeHTML(unit)}`}</span></li>`,
    )
    .join("");
  return `<div class="causes-chart"><svg class="causes-pie" viewBox="0 0 200 200" aria-label="${escapeHTML(label)}比例，詳細數值見旁邊列表">${slices}</svg><ul class="pie-legend">${legend}</ul></div><p class="note">${unit === "%" ? "將滑鼠移到色塊可查看比例；圓餅按各類比例的合計繪製，四捨五入可能使合計略有差異。" : `將滑鼠移到色塊可查看名稱與數值；百分比以圖中列出的${unit === "人" ? "人數" : "數值"}合計為分母。`}</p>`;
}

function chartHTML(d) {
  const ents = visible().filter((r) => r.has),
    ys = d.years,
    W = chartWidth(),
    H = W < 520 ? 280 : 360;
  const m = { l: W < 520 ? 34 : 42, r: 12, t: 12, b: 26 };
  if (!ents.length) return '<div class="empty">所選地區在資料集中皆無觀測值。</div>';
  let mx = 0;
  ents.forEach((r) =>
    ys.forEach((y) => {
      const s = d.series[r.code];
      const v = Math.max(s.values[y] ?? 0, ents.length === 1 ? (s.ci[y]?.[1] ?? 0) : 0);
      if (v > mx) mx = v;
    }),
  );
  const top = Math.ceil(mx * 1.05) || 1;
  const x = (y) =>
    m.l + (ys.length > 1 ? (y - ys[0]) / (ys[ys.length - 1] - ys[0]) : 0.5) * (W - m.l - m.r);
  const yy = (v) => H - m.b - (v / top) * (H - m.t - m.b);

  let g = "";
  for (let i = 0; i <= 5; i++) {
    const v = (top * i) / 5;
    g +=
      `<line x1="${m.l}" x2="${W - m.r}" y1="${yy(v)}" y2="${yy(v)}" stroke="var(--line)"/>` +
      `<text x="${m.l - 6}" y="${yy(v) + 4}" text-anchor="end">${v.toFixed(v < 10 ? 1 : 0)}</text>`;
  }
  const step = Math.max(1, Math.ceil(ys.length / (W < 520 ? 5 : 9)));
  ys.forEach((y, i) => {
    if (i % step === 0 || i === ys.length - 1)
      g += `<text x="${x(y)}" y="${H - 8}" text-anchor="middle">${y}</text>`;
  });

  const paths = ents
    .map((r) => {
      const vals = d.series[r.code].values;
      const p = ys
        .filter((y) => vals[y] != null)
        .map((y, i) => (i ? "L" : "M") + x(y).toFixed(1) + " " + yy(vals[y]).toFixed(1))
        .join("");
      return `<path d="${p}" fill="none" stroke="${color(r.name)}" stroke-width="2.2" stroke-linejoin="round" ${r.source ? 'stroke-dasharray="6 4"' : ""}/>`;
    })
    .join("");

  let band = "";
  if (ents.length === 1) {
    const r = ents[0],
      ci = d.series[r.code].ci,
      p = ys.filter((y) => ci[y]);
    if (p.length > 1) {
      const up = p
        .map((y, i) => (i ? "L" : "M") + x(y).toFixed(1) + " " + yy(ci[y][1]).toFixed(1))
        .join("");
      const lo = p
        .slice()
        .reverse()
        .map((y) => "L" + x(y).toFixed(1) + " " + yy(ci[y][0]).toFixed(1))
        .join("");
      band = `<path d="${up}${lo}Z" fill="${color(r.name)}" opacity=".15"/>`;
    }
  }

  const leg = ents
    .map(
      (r) =>
        `<span style="margin-right:14px"><span class="sw" style="display:inline-block;background:${color(r.name)}"></span> ${r.name}</span>`,
    )
    .join("");
  const pct = (v) => (v == null ? "—" : v.toFixed(1) + "%");
  const sum = d.summary
    .map(
      (s) =>
        `<tr><td>${s.name}</td><td>${fmt(s.first)}（${s.first_year}）</td><td>${fmt(s.last)}（${s.last_year}）</td><td>${pct(s.change_pct)}</td><td>${pct(s.cagr_pct)}</td></tr>`,
    )
    .join("");

  return (
    `<div class="chartbox" id="cb"><svg viewBox="0 0 ${W} ${H}" id="sv" role="img" aria-label="新生兒死亡率趨勢圖">${g}${band}${paths}<line id="vl" y1="${m.t}" y2="${H - m.b}" stroke="var(--muted)" stroke-dasharray="3 3" style="display:none"/></svg><div class="tip" id="tip"></div></div>` +
    `<div style="margin-top:6px;font-size:13px">${leg}</div>` +
    (d.missing.length ? `<p class="note">資料集中沒有：${d.missing.join("、")}。</p>` : "") +
    `<div class="tbl" style="max-height:none"><table><thead><tr><th>國家／地區</th><th>起始值</th><th>最新值</th><th>總變化</th><th>年均降幅</th></tr></thead><tbody>${sum}</tbody></table></div>` +
    `<p class="note">單位：每 1,000 名活產。年均降幅＝期間內每年平均下降的百分比。虛線為非 WHO 的官方統計；只選一個 WHO 地區時，陰影為 95% 不確定區間。</p>`
  );
}

function bindTip(d) {
  const sv = $("sv"),
    tip = $("tip"),
    vl = $("vl");
  if (!sv) return;
  const ys = d.years,
    ents = visible().filter((r) => r.has),
    W = chartWidth(),
    ml = W < 520 ? 34 : 42,
    mr = 12;
  const xOf = (y) =>
    ml + (ys.length > 1 ? (y - ys[0]) / (ys[ys.length - 1] - ys[0]) : 0.5) * (W - ml - mr);
  sv.onpointermove = (e) => {
    const r = sv.getBoundingClientRect(),
      px = ((e.clientX - r.left) / r.width) * W;
    let best = ys[0],
      bd = 1e9;
    for (const y of ys) {
      const dd = Math.abs(xOf(y) - px);
      if (dd < bd) {
        bd = dd;
        best = y;
      }
    }
    vl.setAttribute("x1", xOf(best));
    vl.setAttribute("x2", xOf(best));
    vl.style.display = "";
    tip.innerHTML =
      "<b>" +
      best +
      "</b><br>" +
      ents
        .map(
          (en) =>
            `<span style="color:${color(en.name)}">●</span> ${en.name}：${fmt(d.series[en.code].values[best])}`,
        )
        .join("<br>");
    tip.style.display = "block";
    const cb = $("cb").getBoundingClientRect(),
      left = e.clientX - cb.left + 14;
    tip.style.left = Math.min(left, cb.width - tip.offsetWidth - 4) + "px";
    tip.style.top = e.clientY - cb.top + 10 + "px";
  };
  sv.onpointerleave = () => {
    tip.style.display = "none";
    vl.style.display = "none";
  };
}

function rankHTML(d) {
  const rows = d.rows
    .map((r, i) => {
      const births = state.births.records?.[r.code]?.[d.year];
      const birthLabel =
        births == null
          ? "出生人數：資料未提供"
          : `出生人數（估計）：${births.toLocaleString("zh-TW")} 人`;
      return `<div class="bar"><span class="rank-country"><span>${i + 1}. ${escapeHTML(r.name)}</span><small>${birthLabel}</small></span><span><i style="width:${(r.value / d.max) * 100}%"></i></span><b>${fmt(r.value)}</b></div>`;
    })
    .join("");
  return (
    `<div class="rank-list">${rows || '<div class="empty">此年份沒有資料</div>'}</div>` +
    `<p class="note">出生人數為 <a href="https://population.un.org/wpp/" target="_blank" rel="noopener noreferrer">聯合國世界人口展望 2024</a> 的估計值，由 UNICEF 提供；與實際出生登記人數可能不同。僅比較本站收錄地區，按 ${d.year} 年死亡率點估計由低到高排序。排名不代表差異有統計顯著性；地方官方統計與 WHO 模型估計不完全可比。${d.missing.length ? "此年份無死亡率資料：" + d.missing.join("、") + "。" : ""}</p>`
  );
}

function tableHTML(d) {
  const ents = visible(),
    ys = state.asc ? d.years : d.years.slice().reverse();
  const cell = (r, y) => {
    const s = d.series[r.code];
    return `<td class="mortality-value">${fmt(s?.values[y])}</td>`;
  };
  return (
    `<div class="tbl"><table><thead><tr><th>年份</th>${ents.map((r) => `<th>${r.name}</th>`).join("")}</tr></thead>` +
    `<tbody>${ys.map((y) => `<tr><td>${y}</td>${ents.map((r) => cell(r, y)).join("")}</tr>`).join("")}</tbody></table></div>` +
    `<p class="note">單位：每 1,000 名活產；「—」表示資料集無此觀測值。台灣、澳門為地方官方統計，與 WHO 模型估計不完全可比。</p>`
  );
}

function escapeHTML(value) {
  return String(value ?? "").replace(
    /[&<>"']/g,
    (char) =>
      ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;",
      })[char],
  );
}

function officialConditionsHTML(bank) {
  const coverage = bank.data_coverage || {};
  const indicators = bank.context_indicators || [];
  const coverageText = coverage.record_count
    ? `本次收錄 ${coverage.country_count} 個國家／地區、${coverage.indicator_count} 項指標，共 ${coverage.record_count} 筆資料。`
    : "";
  return `<section class="official-conditions" aria-label="官方資料">
    <h4>官方資料</h4><p>${escapeHTML(coverageText)}</p>
    <p class="note">WHO 死亡率快照取得日期：${escapeHTML((state.meta.mortality_snapshot?.retrieved_at || "").slice(0, 10) || "未記錄")}；這不是各資料的統計年份，也不代表台灣、澳門地方統計的更新時間。地方資料發布及取得日期：尚未記錄。<a href="https://data.who.int/indicators/i/A4C49D3" target="_blank" rel="noopener noreferrer">WHO 指標與方法</a></p>
    <p class="note">每國每年可取得的指標不同；調查年可能涵蓋前幾年的出生個案，官方估計年也不等於當年實地調查。出生體重與早產比例為出生結果資料，未拿來作100%服務覆蓋比較。</p>
    ${
      !indicators.length
        ? "<p>選擇國家與年份後，顯示已收錄的指標與實際資料年。</p>"
        : `<p class="note">所選國家／地區共收錄 ${bank.country_data_count} 筆；下列每項配對所選年，無同年資料時列出最近資料年。</p>
      <div class="official-indicator-grid">${indicators
        .map(
          (item) => `<article class="official-indicator">
        <strong>${escapeHTML(item.indicator_name)}</strong>
        <p class="official-value">${escapeHTML(item.value)}${escapeHTML(item.unit)}</p>
        <p>${escapeHTML(item.kind_label)} · ${escapeHTML(item.status_label)}</p>
        ${item.lower_bound != null && item.upper_bound != null ? `<p class="note">來源區間：${escapeHTML(item.lower_bound)}–${escapeHTML(item.upper_bound)}</p>` : ""}
        <details><summary>資料範圍與來源</summary>
          ${item.reference_period ? `<p>參考期間：${escapeHTML(item.reference_period)}</p>` : ""}
          ${item.underlying_source_year ? `<p>估計所據來源年：${escapeHTML(item.underlying_source_year)}</p>` : ""}
          ${[
            item.period_note,
            item.method_note,
            item.definition,
            item.reference_period_description,
            item.source_notes,
            item.notes,
          ]
            .filter(Boolean)
            .map((note) => `<p>${escapeHTML(note)}</p>`)
            .join("")}
          ${item.model_predicted_without_eligible_location_input ? "<p>此為模型推估；來源未納入符合模型條件的當地輸入資料。</p>" : ""}
          <p><a href="${escapeHTML(item.source_url)}" target="_blank" rel="noopener noreferrer">${escapeHTML(item.source_title)}</a></p>
          ${item.source_workbook_url ? `<p><a href="${escapeHTML(item.source_workbook_url)}" target="_blank" rel="noopener noreferrer">估計所據來源工作簿</a></p>` : ""}
          ${item.metadata_url ? `<p><a href="${escapeHTML(item.metadata_url)}" target="_blank" rel="noopener noreferrer">官方指標定義</a></p>` : ""}
        </details>
      </article>`,
        )
        .join("")}</div>`
    }
  </section>`;
}

function detailYearOptions(years) {
  const placeholder = `<option value="" ${state.recYear === "" ? "selected" : ""}>未選擇</option>`;
  return (
    placeholder +
    years
      .slice()
      .reverse()
      .map(
        (year) =>
          `<option value="${year}" ${String(year) === String(state.recYear) ? "selected" : ""}>${year}</option>`,
      )
      .join("")
  );
}

function updateDetailContext(data) {
  const indicator = data.indicator;
  const selected = regions().find((item) => item.code === state.recCode);
  const hasYear = Boolean(state.recCode && state.recYear);
  const targetText = !hasYear
    ? "選擇國家與年份後顯示比較"
    : data.comparison === "at_or_below"
      ? "不高於目標參考值"
      : data.comparison === "above"
        ? "高於目標參考值"
        : "此年無可用觀測值";
  $("rec-metric-label").textContent = state.recYear
    ? `新生兒死亡率・${state.recYear}`
    : "新生兒死亡率";
  $("rec-rate").textContent = hasYear && indicator.value != null ? fmt(indicator.value) : "—";
  $("rec-ci").textContent = hasYear
    ? indicator.ci
      ? `95% 不確定區間 ${fmt(indicator.ci[0])}–${fmt(indicator.ci[1])}`
      : "此資料沒有不確定區間"
    : !state.recCode
      ? "選擇國家和年份後顯示指標。"
      : selected?.data_years.length
        ? `已選擇${selected.name}，請選擇年份。`
        : `${selected?.name || "此地區"}沒有可用指標資料。`;
  $("rec-target").innerHTML = `SDG 2030 參考值：${data.target.value} / 1,000<br>${targetText}`;
  $("rec-source-note").textContent = hasYear
    ? indicator.source_note
    : !state.recCode
      ? "尚未選擇國家與年份。"
      : selected?.data_years.length
        ? `已選擇${selected.name}；選擇年份後顯示死亡率資料。`
        : `${selected?.name || "此地區"}無指標資料。`;
}

function drawDetailControls() {
  const countryOptions = ['<option value="">未選擇</option>'].concat(
    regions().map(
      (item) =>
        `<option value="${escapeHTML(item.code)}">${escapeHTML(item.name)}${item.data_years.length ? "" : "（無指標資料）"}</option>`,
    ),
  );
  $("rec-country").innerHTML = countryOptions.join("");
  $("rec-country").value = state.recCode;
  drawDetailCountryList();
  updateDetailYearOptions();
}

function drawDetailCountryList() {
  const search = $("rec-country-search").value.trim().toLowerCase();
  const selected = regions().find((item) => item.code === state.recCode);
  $("rec-country-label").textContent = selected ? selected.name : "未選擇";
  $("rec-country-list").innerHTML =
    regions()
      .filter(
        (item) =>
          (state.tab !== "causes" ||
            $("development").value === "all" ||
            developmentGroup(item.code) === $("development").value) &&
          (item.name.toLowerCase().includes(search) || item.code.toLowerCase().includes(search)),
      )
      .map(
        (item) =>
          `<label><input type="radio" name="rec-country-choice" value="${escapeHTML(item.code)}" ${state.recCode === item.code ? "checked" : ""}><span class="sw" style="background:${state.recCode === item.code ? color(item.name) : "#9db4be"}"></span><span>${escapeHTML(item.name)}${item.data_years.length ? "" : "（無指標資料）"}</span></label>`,
      )
      .join("") || '<div class="empty">沒有符合的結果</div>';
}

function updateProvinceOptions() {
  const items = state.provinces[state.recCode] || [];
  $("province").innerHTML =
    '<option value="">全部</option>' +
    items
      .map((item) => `<option value="${escapeHTML(item.id)}">${escapeHTML(item.name)}</option>`)
      .join("");
  $("province").disabled = !state.recCode || !items.length;
  $("province-button").disabled = $("province").disabled;
  renderChoiceMenu("province", "province");
  $("province-note").firstChild.textContent = !state.recCode
    ? "先選擇國家／地區。"
    : items.length
      ? "僅部分省份及年份有死因資料。"
      : "此地區目前沒有行政區清單。";
}

function updateDetailYearOptions() {
  const selected = regions().find((item) => item.code === state.recCode);
  const availableYears = selected ? state.meta.years : [];
  const select = $("rec-year");
  if (!select) return;
  select.disabled = !state.recCode || availableYears.length === 0;
  select.innerHTML = detailYearOptions(availableYears);
  select.value = state.recYear;
  $("rec-year-button").disabled = select.disabled;
  renderChoiceMenu("rec-year", "rec-year");
}

function renderChoiceMenu(prefix, selectId) {
  const select = $(selectId);
  const search = $(`${prefix}-search`)?.value.trim().toLocaleLowerCase() || "";
  const selected = select.selectedOptions[0];
  $(`${prefix}-label`).textContent = selected?.textContent || "未選擇";
  const options = Array.from(select.options).filter((option) =>
    option.textContent.toLocaleLowerCase().includes(search),
  );
  $(`${prefix}-list`).innerHTML =
    options
      .map(
        (option) =>
          `<label title="${escapeHTML(option.textContent)}"><input type="radio" name="${prefix}-choice" value="${escapeHTML(option.value)}" ${option.selected ? "checked" : ""}><span>${escapeHTML(option.textContent)}</span></label>`,
      )
      .join("") || '<div class="empty">沒有符合的結果</div>';
}

const menuCleanups = new Map();
function bindChoiceMenu(prefix, selectId) {
  const button = $(`${prefix}-button`),
    panel = $(`${prefix}-panel`),
    wrap = $(`${prefix}-wrap`);
  menuCleanups.get(prefix)?.();
  const close = () => {
    panel.hidden = true;
    button.setAttribute("aria-expanded", "false");
  };
  button.onclick = () => {
    const open = panel.hidden;
    panel.hidden = !open;
    button.setAttribute("aria-expanded", String(open));
    if (open) $(`${prefix}-search`)?.focus({ preventScroll: true });
  };
  if ($(`${prefix}-search`))
    $(`${prefix}-search`).oninput = () => renderChoiceMenu(prefix, selectId);
  $(`${prefix}-list`).onclick = (event) => {
    if (!event.target.matches('input[type="radio"]')) return;
    $(selectId).value = event.target.value;
    renderChoiceMenu(prefix, selectId);
    $(selectId).dispatchEvent(new Event("change"));
    close();
    button.focus();
  };
  const onOutside = (event) => {
    if (!wrap.contains(event.target)) close();
  };
  const onKey = (event) => {
    if (event.key === "Escape" && !panel.hidden) {
      close();
      button.focus();
    }
  };
  document.addEventListener("click", onOutside);
  document.addEventListener("keydown", onKey);
  menuCleanups.set(prefix, () => {
    document.removeEventListener("click", onOutside);
    document.removeEventListener("keydown", onKey);
  });
  renderChoiceMenu(prefix, selectId);
}

function updateRangeLabels() {
  $("range-from").value = String(state.from);
  $("range-to").value = String(state.to);
  renderChoiceMenu("range-from", "range-from");
  renderChoiceMenu("range-to", "range-to");
  $("from-value").textContent = state.from;
  $("to-value").textContent = state.to;
  const min = Number($("from").min),
    max = Number($("to").max);
  const percent = (year) => (max === min ? 0 : ((year - min) / (max - min)) * 100);
  const track = document.querySelector(".dual-range");
  track.style.setProperty("--range-start", `${percent(state.from)}%`);
  track.style.setProperty("--range-end", `${percent(state.to)}%`);
  $("from").style.zIndex = state.from === max ? 3 : 2;
  $("to").style.zIndex = state.to === min ? 3 : 2;
}

function markDetailContextLoading() {
  const selected = regions().find((item) => item.code === state.recCode);
  $("rec-metric-label").textContent = state.recYear
    ? `新生兒死亡率・${state.recYear}`
    : "新生兒死亡率";
  $("rec-rate").textContent = "—";
  $("rec-ci").textContent = state.recYear
    ? "正在載入所選年份資料…"
    : !state.recCode
      ? "選擇國家和年份後顯示指標。"
      : selected?.data_years.length
        ? `已選擇${selected.name}，請選擇年份。`
        : `${selected?.name || "此地區"}沒有可用指標資料。`;
  $("rec-target").innerHTML = "SDG 2030 參考值：12 / 1,000<br>選擇國家與年份後顯示比較";
  $("rec-source-note").textContent = state.recYear
    ? "正在載入所選國家／年份資料…"
    : !state.recCode
      ? "尚未選擇國家與年份。"
      : selected?.data_years.length
        ? `已選擇${selected.name}；選擇年份後顯示死亡率資料。`
        : `${selected?.name || "此地區"}無指標資料。`;
}

function bindDetailSelectionEvents() {
  $("rec-country").onchange = (event) => {
    state.recCode = event.target.value;
    updateProvinceOptions();
    const country = regions().find((item) => item.code === state.recCode);
    state.sel.clear();
    if (country) state.sel.add(country.name);
    drawList();
    drawDetailCountryList();
    updateDetailYearOptions();
    markDetailContextLoading();
    render();
  };
  $("rec-year").onchange = (event) => {
    if (event.target.value) syncYear(+event.target.value);
    else state.recYear = "";
    markDetailContextLoading();
    render();
  };
}

// A single-year choice is shared; the chart retains its starting year.
function syncYear(year) {
  state.rankYear = year;
  $("single-year").value = String(year);
  renderChoiceMenu("single-year", "single-year");
  state.recYear = String(year);
  state.to = year;
  if (state.from > year) state.from = year;
  $("from").value = state.from;
  $("to").value = state.to;
  updateRangeLabels();
  updateDetailYearOptions();
}

function syncCountryFromChart() {
  const selected = visible();
  state.recCode = selected.length === 1 ? selected[0].code : "";
  updateProvinceOptions();
  $("rec-country").value = state.recCode;
  drawDetailCountryList();
  updateDetailYearOptions();
}

function animateVisibleHeadings(view) {
  if (view.style.visibility !== "hidden" && !matchMedia("(prefers-reduced-motion: reduce)").matches)
    animateShortHeadings(view);
}

// Animate only short, plain-text page headings. The original accessible name
// stays stable while the visual characters settle from left to right.
function animateShortHeadings(view) {
  const alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789";
  const headings = [...view.querySelectorAll("h2,h3,h4")]
    .filter(
      (h) =>
        !h.children.length &&
        [...h.textContent.trim()].length > 0 &&
        [...h.textContent.trim()].length <= 20,
    )
    .slice(0, 4);
  for (const heading of headings) {
    const original = heading.textContent,
      chars = [...original],
      span = document.createElement("span");
    heading.setAttribute("aria-label", original);
    span.setAttribute("aria-hidden", "true");
    heading.replaceChildren(span);
    const begin = performance.now(),
      duration = 650;
    const step = (now) => {
      if (!heading.isConnected) return;
      const progress = Math.min(1, (now - begin) / duration);
      const settled = Math.floor(progress * chars.length);
      span.textContent = chars
        .map((ch, i) =>
          i < settled || /\s/.test(ch) ? ch : alphabet[Math.floor(Math.random() * alphabet.length)],
        )
        .join("");
      if (progress < 1) requestAnimationFrame(step);
      else {
        heading.textContent = original;
        heading.removeAttribute("aria-label");
      }
    };
    requestAnimationFrame(step);
  }
}

let transitionId = 0;
async function switchTab(tab) {
  if (tab === state.tab) return;
  const id = ++transitionId,
    view = $("view");
  const previous = document.querySelector(".old-view");
  const old = (previous || view).cloneNode(true);
  previous?.remove();
  old.style.visibility = "visible";
  old.removeAttribute("id");
  old.classList.add("old-view");
  const bounds = view.getBoundingClientRect();
  Object.assign(old.style, {
    position: "fixed",
    left: `${bounds.left}px`,
    top: `${bounds.top}px`,
    width: `${bounds.width}px`,
    height: `${bounds.height}px`,
    overflow: "hidden",
    pointerEvents: "none",
    zIndex: "5",
    background: getComputedStyle(view).backgroundColor,
  });
  document.body.appendChild(old);
  view.style.visibility = "hidden";
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  // Respond immediately, retaining a faint image until slow requests finish.
  const fade = reduce
    ? Promise.resolve()
    : old.animate(
        [
          { opacity: 1, transform: "translateY(0)" },
          { opacity: 0.22, transform: "translateY(-8px)" },
        ],
        { duration: 180, easing: "ease-in", fill: "forwards" },
      ).finished;
  state.tab = tab;
  if (tab === "rank") syncYear(state.rankYear);
  if (tab === "causes") {
    $("development").value = "all";
    renderChoiceMenu("development", "development");
    updateProvinceOptions();
  }
  drawDetailCountryList();
  await Promise.all([render(), fade]);
  if (id !== transitionId) {
    old.remove();
    return;
  }
  old.remove();
  view.style.visibility = "";
  if (!reduce) {
    view.animate(
      [
        { opacity: 0, transform: "translateY(8px)" },
        { opacity: 1, transform: "translateY(0)" },
      ],
      { duration: 220, easing: "ease-out" },
    );
    animateShortHeadings(view);
  }
}

// ── 事件 ─────────────────────────────────────────
function bindEvents() {
  bindChoiceMenu("range-from", "range-from");
  bindChoiceMenu("range-to", "range-to");
  bindChoiceMenu("single-year", "single-year");
  bindChoiceMenu("development", "development");
  bindChoiceMenu("province", "province");
  bindChoiceMenu("rec-year", "rec-year");
  $("province-clear").onclick = () => {
    $("province").value = "";
    renderChoiceMenu("province", "province");
    $("province-panel").hidden = true;
    $("province-button").setAttribute("aria-expanded", "false");
    $("province-button").focus();
    render();
  };
  $("development").onchange = () => {
    const group = $("development").value;
    if (group !== "all" && state.recCode && developmentGroup(state.recCode) !== group) {
      $("rec-country").value = "";
      $("rec-country").dispatchEvent(new Event("change"));
    }
    drawDetailCountryList();
  };
  $("province").onchange = render;
  const dp = $("ddp"),
    db = $("dd"),
    tog = (o) => {
      dp.hidden = !o;
      db.setAttribute("aria-expanded", o);
    };
  const recPanel = $("rec-country-panel"),
    recButton = $("rec-country-button");
  const showRec = (open) => {
    recPanel.hidden = !open;
    recButton.setAttribute("aria-expanded", String(open));
  };
  recButton.onclick = () => {
    showRec(recPanel.hidden);
    if (!recPanel.hidden) $("rec-country-search").focus({ preventScroll: true });
  };
  $("rec-country-search").oninput = drawDetailCountryList;
  $("rec-country-list").onchange = (event) => {
    $("rec-country").value = event.target.value;
    $("rec-country").dispatchEvent(new Event("change"));
    showRec(false);
    recButton.focus();
  };
  $("rec-country-clear").onclick = () => {
    $("rec-country").value = "";
    $("rec-country").dispatchEvent(new Event("change"));
    showRec(false);
    recButton.focus();
  };
  document.addEventListener("click", (event) => {
    if (!$("rec-country-wrap").contains(event.target)) showRec(false);
  });
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && !recPanel.hidden) {
      showRec(false);
      recButton.focus();
    }
  });
  $("clist").onchange = (e) => {
    e.target.checked ? state.sel.add(e.target.value) : state.sel.delete(e.target.value);
    syncCountryFromChart();
    drawList();
    tog(false);
    db.focus({ preventScroll: true });
    render();
  };
  $("q").oninput = drawList;
  $("all").onclick = () => {
    regions().forEach((r) => state.sel.add(r.name));
    syncCountryFromChart();
    drawList();
    render();
  };
  $("none").onclick = () => {
    state.sel.clear();
    syncCountryFromChart();
    drawList();
    render();
  };
  $("range-from").onchange = (e) => {
    state.from = +e.target.value;
    if (state.from > state.to) syncYear(state.from);
    $("from").value = state.from;
    updateRangeLabels();
    render();
  };
  $("range-to").onchange = (e) => {
    syncYear(+e.target.value);
    render();
  };
  $("single-year").onchange = (e) => {
    syncYear(+e.target.value);
    render();
  };
  $("from").oninput = () => {
    state.from = +$("from").value;
    if (state.from > state.to) syncYear(state.from);
    updateRangeLabels();
    render();
  };
  $("to").oninput = () => {
    syncYear(+$("to").value);
    render();
  };
  $("csv").onclick = () => {
    // CSV 由 Python 產生
    const a = document.createElement("a");
    a.href = "/api/export.csv?" + query();
    a.download = "unicef-neonatal-mortality.csv";
    a.click();
  };
  document
    .querySelectorAll("[data-tab]")
    .forEach((b) => (b.onclick = () => switchTab(b.dataset.tab)));
  db.onclick = () => {
    tog(dp.hidden);
    if (!dp.hidden) $("q").focus({ preventScroll: true });
  };
  document.addEventListener("click", (e) => {
    if (!$("ddw").contains(e.target)) tog(false);
  });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && !dp.hidden) {
      tog(false);
      db.focus();
    }
  });
  let lastW = 0,
    rt;
  window.addEventListener("resize", () => {
    clearTimeout(rt);
    rt = setTimeout(() => {
      const w = $("view").clientWidth;
      if (w !== lastW) {
        lastW = w;
        if (state.meta && state.tab === "chart" && state.sel.size) render();
      }
    }, 120);
  });
}

async function init() {
  try {
    state.meta = await getJSON("/api/meta");
  } catch (e) {
    $("status").textContent = "無法連線到後端，請先執行 python server.py。";
    $("view").innerHTML = '<div class="empty err">無法連線到 Python 後端。</div>';
    return;
  }
  try {
    state.births = await getJSON("/births.json");
  } catch (e) {
    state.births = {};
  }
  try {
    state.provinces = await getJSON("/provinces.json");
  } catch (e) {
    state.provinces = {};
  }
  try {
    state.provincialCauses = await getJSON("/provincial-causes.json");
  } catch (e) {
    state.provincialCauses = {};
  }
  try {
    const extra = await getJSON("/api/provincial-extra");
    for (const [country, areas] of Object.entries(extra)) {
      const current = (state.provincialCauses[country] ||= {});
      for (const [area, years] of Object.entries(areas))
        current[area] =
          country === "JPN"
            ? { ...(current[area] || {}), ...years }
            : { ...years, ...(current[area] || {}) };
    }
  } catch (e) {
    console.warn("補充省份資料無法載入", e);
  }
  try {
    const extra = await getJSON("/cdc-state-partial.json");
    for (const [country, areas] of Object.entries(extra)) {
      const current = (state.provincialCauses[country] ||= {});
      for (const [area, years] of Object.entries(areas))
        current[area] = { ...years, ...(current[area] || {}) };
    }
  } catch (e) {
    console.warn("CDC 州級補充資料無法載入", e);
  }
  try {
    const extra = await getJSON("/germany-first-week-partial.json");
    for (const [country, areas] of Object.entries(extra)) {
      const current = (state.provincialCauses[country] ||= {});
      for (const [area, years] of Object.entries(areas))
        current[area] = { ...years, ...(current[area] || {}) };
    }
  } catch (e) {
    console.warn("德國州級補充資料無法載入", e);
  }
  const ys = state.meta.years;
  for (const id of ["single-year", "range-from", "range-to"])
    $(id).innerHTML = ys
      .slice()
      .reverse()
      .map((y) => `<option value="${y}">${y}</option>`)
      .join("");
  $("single-year").value = String(state.meta.rank_year);
  state.from = ys[0];
  state.to = ys[ys.length - 1];
  state.rankYear = state.meta.rank_year;
  state.recCode = "";
  state.recYear = "";
  for (const id of ["from", "to"]) {
    $(id).min = ys[0];
    $(id).max = ys[ys.length - 1];
  }
  $("from").value = state.from;
  $("to").value = state.to;
  updateRangeLabels();
  $("status").textContent = state.meta.status;
  drawDetailControls();
  bindDetailSelectionEvents();
  bindEvents();
  drawList();
  render();
}
init();
