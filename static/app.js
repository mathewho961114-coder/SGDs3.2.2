'use strict';
// 前端只負責畫面與互動；資料、統計、排名、CSV 都由 server.py 的 API 提供。

const $ = id => document.getElementById(id);
const state = {
  meta: null,          // 伺服器提供的地區與年份資訊
  sel: new Set(),      // 趨勢圖或資料表選取的地區
  from: 0,
  to: 0,
  tab: 'chart',
  asc: false,
  rankYear: 0,
  recCode: '',         // 改善方向使用的國家與年份
  recYear: '',
  recQuery: '',
  bankQuery: '',
  bankTopic: ''
};
state.provinces = {};
state.provincialCauses = {};
const cache = new Map();   // 資料是靜態的，同一個網址只抓一次
let token = 0;             // 避免快速切換時舊回應蓋掉新畫面

async function getJSON(url) {
  if (!cache.has(url)) {
    const r = await fetch(url);
    if (!r.ok) throw new Error('HTTP ' + r.status);
    cache.set(url, await r.json());
  }
  return cache.get(url);
}

const fmt = v => v == null ? '—' : v.toFixed(2);
const regions = () => state.meta.regions;
const visible = () => regions().filter(r => state.sel.has(r.name));
const query = () => `codes=${visible().map(r => r.code).join(',')}&from=${state.from}&to=${state.to}`;
const chartWidth = () => Math.max(280, Math.round(($('view').clientWidth || 760) - 32));
const color = name => `hsl(${(regions().findIndex(r => r.name === name) * 137.5 + 200) % 360 | 0} 62% 45%)`;

function provincialReferenceHTML(code, province) {
  const periods = state.provincialCauses[code]?.[province]?._periods || [];
  return periods.map(d => {
    const table = d.rows.map(row => `<tr><td>${escapeHTML(row.cause)}</td><td>${escapeHTML(row.age_values[0])}</td><td>${escapeHTML(row.age_values[1])}</td><td>${escapeHTML(row.age_values[2])}</td><td>${escapeHTML(row.value)}</td></tr>`).join('');
    const cards = weeklyLeaders(d).map(group => `<article class="week-card"><h4>${escapeHTML(group.label)}</h4>${group.leaders ? group.leaders.map(row => `<p>${escapeHTML(row.cause)}：<strong>${escapeHTML(row.value)} 人</strong></p>`).join('') : '<p>資料不足，無法確認主要死因及死亡人數。</p>'}</article>`).join('');
    return `<section class="age-unavailable"><h3>跨年參考：${escapeHTML(d.period)}</h3><p>${escapeHTML(d.source_note)}</p><div class="tbl"><table><thead><tr><th>自然死因類別</th><th>未滿 1 天</th><th>1–6 天</th><th>7–27 天</th><th>0–27 天</th></tr></thead><tbody>${table}</tbody></table></div><h4>各日齡組主要自然死因</h4><div class="week-grid">${cards}</div><p class="note">資料僅有 7–27 天合計，不能拆分後三週。<a href="${escapeHTML(d.source)}" target="_blank" rel="noopener noreferrer">昆士蘭州官方報告表 2.1</a></p></section>`;
  }).join('');
}

// ── 左側地區下拉選單 ─────────────────────────────
function drawList() {
  const q = $('q').value.trim();
  const n = state.sel.size;
  $('ddt').textContent = n ? (n <= 2 ? [...state.sel].join('、') : `已選 ${n} 個地區（共 ${regions().length}）`) : '請選擇地區';
  $('clist').innerHTML = regions()
    .filter(r => !q || r.name.includes(q) || r.code.toLowerCase().includes(q.toLowerCase()))
    .map(r => {
      const tag = !r.has ? '<small style="color:var(--muted)">（無資料）</small>'
        : r.source ? `<small style="color:var(--muted)">（${r.source}）</small>` : '';
      const on = state.sel.has(r.name);
      return `<label><input type="checkbox" value="${r.name}" ${on ? 'checked' : ''}>` +
        `<span class="sw" style="background:${on ? color(r.name) : '#9db4be'}"></span>${r.name} ${tag}</label>`;
    }).join('') || '<div class="empty">沒有符合的結果</div>';
}

// ── 主畫面 ───────────────────────────────────────
async function render() {
  const my = ++token;
  document.querySelectorAll('[data-tab]').forEach(b => b.setAttribute('aria-selected', b.dataset.tab === state.tab));
  document.querySelector('.wrap').classList.toggle('recommendations-mode', state.tab === 'recommendations' || state.tab === 'official' || state.tab === 'causes');
  document.querySelector('.wrap').classList.toggle('causes-mode', state.tab === 'causes');
  const view = $('view');
  if ((state.tab === 'chart' || state.tab === 'table') && !state.sel.size) {
    view.innerHTML = '<div class="empty">請先從左側「國家／地區」下拉選單勾選要查詢的地區。</div>';
    return;
  }
  try {
    let html, after = () => {};
    if (state.tab === 'causes') {
      if (!state.recCode || !state.recYear) {
        view.innerHTML = '<div class="empty">請先在左側選擇國家／地區及年份。</div>';
        return;
      }
      view.innerHTML = '<div class="empty" role="status">正在查詢死因資料…</div>';
      const province = $('province').value;
      let d;
      if (province) {
        d = state.provincialCauses[state.recCode]?.[province]?.[state.recYear] || {status:'ok', rows:[], source_kind:'PROVINCE', source_note:'目前尚未接入此省份及年份的死因資料；不以全國數值代替。', age_note:'此省份及年份尚無可核實的日齡死因資料。', source_links:[]};
      } else {
        const response = await fetch(`/api/causes?code=${encodeURIComponent(state.recCode)}&year=${encodeURIComponent(state.recYear)}`);
        if (!response.ok) throw new Error('HTTP ' + response.status);
        d = await response.json();
      }
      if (my !== token) return;
      $('rec-ci').textContent = '死因及日齡資料顯示於右側。';
      $('rec-source-note').textContent = '新生兒死亡率與死因為不同指標，請參考右側資料來源。';
      const name = regions().find(r => r.code === state.recCode)?.name || state.recCode;
      const unit = d.unit === '%' ? '%' : '人';
      const content = d.status !== 'ok' ? '<p role="alert">WHO 資料暫時無法連線，請稍後再試。</p>' : !d.rows.length ? '<p>目前沒有取得所選地區與年份的 0–27 天死因資料；缺資料不代表死亡人數為零。</p>' : `${causesPieHTML(d.rows, '死亡原因', unit)}<div class="tbl"><table><thead><tr><th>死亡原因</th><th>出生後天數分組</th><th>${unit === '%' ? '所占比例（%）' : '死亡人數'}</th><th>不確定區間</th></tr></thead><tbody>${d.rows.map(r => `<tr><td>${escapeHTML(r.cause)}</td><td>${escapeHTML(r.age)}</td><td>${escapeHTML(r.value)}</td><td>${r.low == null || r.high == null ? '—' : `${escapeHTML(r.low)}–${escapeHTML(r.high)}`}</td></tr>`).join('')}</tbody></table></div>`;
      const isCDC = d.source_kind === 'CDC';
      const isMDB = d.source_kind === 'WHO_MDB';
      const sourceNote = d.source_note || (isCDC ? '美國 CDC 2023 年出生與嬰兒死亡連結檔的加權人數，四捨五入可能使合計略有差異。' : isMDB ? '資料源自 WHO Mortality Database，各國通報死亡登記；死因分類及分析由本系統整理，並非 WHO 的分析。來源限制為非商業用途。各地登記完整度與編碼方式可能不同。' : 'WHO 模型估計，範圍為出生後 0–27 天；部分地區及年份可能無資料。');
      const ageNote = d.age_note || (isCDC ? '表格列出各死因在 0–6 天及 7–27 天的加權人數；資料未提供逐日明細，無法計算實際平均日齡及最小、最大日齡。' : isMDB ? '表格列出各死因在出生當天、1–6 天、7–27 天的登記人數。分組資料無法計算實際平均日齡及最小、最大日齡。' : '目前資料沒有逐日死亡人數，因此無法計算平均或極值，也無法繪製天數分布圓餅圖。');
      const ageRows = d.age_rows || (isMDB ? ['出生當天','出生後 1–6 天','出生後 7–27 天'].map((cause, i) => ({cause, value:d.age_totals[i]})) : []);
      const ageChart = ageRows.length ? causesPieHTML(ageRows, '出生後天數區間', d.age_unit || '人') : '';
      const links = d.source_links || [{url:d.source,title:isCDC ? 'CDC 原始資料表（第 77 頁）' : isMDB ? 'WHO Mortality Database 原始資料與使用條件' : 'WHO 指標說明與資料來源'}];
      const weekly = weeklyLeaders(d).map(group => `<article class="week-card"><h4>${escapeHTML(group.label)}</h4>${group.leaders ? group.leaders.map(row => row.unit === '%' ? `<p>${escapeHTML(row.cause)}：<strong>${escapeHTML(row.value)}%</strong><br>死亡人數未提供。</p>` : `<p>${escapeHTML(row.cause)}：<strong>${escapeHTML(row.value)} 人</strong></p>`).join('') : '<p>資料不足，無法確認主要死因及死亡人數。</p>'}</article>`).join('');
      const place = province ? `${name}・${$('province').selectedOptions[0].textContent}` : name;
      view.innerHTML = `<h2>${escapeHTML(place)}・${escapeHTML(state.recYear)} 新生兒死亡原因</h2><p class="note">${escapeHTML(sourceNote)}</p><h3>死亡原因分布</h3>${content}<section><h3>各日齡組主要死因</h3><p class="note">區間互不重疊；0–未滿 7 天即 0–6 天。其他組需逐週死因人數，資料不足時不推算。若最高數值並列，全部列出；資料可能包含「其他」等彙總類別。</p><div class="week-grid">${weekly}</div></section><section class="age-unavailable"><h3>出生後天數分布</h3><p>${escapeHTML(ageNote)}</p>${ageChart}</section><p class="note">${links.map(link => `<a href="${escapeHTML(link.url)}" target="_blank" rel="noopener noreferrer">${escapeHTML(link.title)}</a>`).join(' · ')}</p>${province ? provincialReferenceHTML(state.recCode, province) : ''}`;
      return;
    } else if (state.tab === 'recommendations' || state.tab === 'official') {
      view.innerHTML = '<div class="empty" role="status">正在載入所選國家／年份的改善方向…</div>';
      markRecommendationContextLoading();
      const url = state.recCode && state.recYear
        ? `/api/recommendations?code=${encodeURIComponent(state.recCode)}&year=${state.recYear}`
        : '/api/recommendations';
      const d = await getJSON(url);
      if (my !== token) return;
      view.innerHTML = state.tab === 'official' ? officialConditionsHTML(d.question_bank) : recommendationsHTML(d);
      if (state.tab === 'recommendations') bindRecommendationEvents(d);
      updateRecommendationContext(d);
      return;
    } else if (state.tab === 'chart') {
      const d = await getJSON('/api/series?' + query());
      html = chartHTML(d); after = () => bindTip(d);
    } else if (state.tab === 'rank') {
      const d = await getJSON('/api/rank?year=' + state.rankYear);
      html = rankHTML(d);
      after = () => { $('ry').onchange = e => { syncYear(+e.target.value); render(); }; };
    } else {
      const d = await getJSON('/api/series?' + query());
      html = tableHTML(d);
      after = () => { $('ys').onclick = () => { state.asc = !state.asc; render(); }; };
    }
    if (my !== token) return;
    view.innerHTML = html;
    after();
  } catch (e) {
    if (my === token) {
      if ((state.tab === 'recommendations' || state.tab === 'official' || state.tab === 'causes') && $('rec-source-note')) {
        $('rec-rate').textContent = '—';
        $('rec-ci').textContent = '目前無法讀取所選年份';
        $('rec-target').textContent = 'SDG 2030 參考值：12 / 1,000';
        $('rec-source-note').textContent = `無法取得資料：${e.message}。請確認 server.py 正在執行。`;
        view.innerHTML = `<div class="empty err" role="alert">無法載入改善方向：${escapeHTML(e.message)}。請確認 server.py 正在執行，並重新選擇國家或年份重試。</div>`;
      } else {
        view.innerHTML = `<div class="empty err">無法取得資料：${escapeHTML(e.message)}。請確認 server.py 正在執行。</div>`;
      }
    }
  }
}

function causesPieHTML(rows, label = '死亡原因', unit = '人') {
  const values = rows.filter(row => Number.isFinite(row.value) && row.value > 0);
  const total = values.reduce((sum, row) => sum + row.value, 0);
  if (!total) return '<p>回傳的估計人數合計為零，無法計算比例。</p>';
  const colors = ['#167c80', '#e9a552', '#6a83b9', '#da7b73', '#8caa78', '#a17cb1', '#d4bf66', '#579ab3', '#bb6b37', '#53669d', '#679b50', '#b34c7f', '#7b8860', '#9c6b58', '#657385', '#9f943a'];
  let position = 0;
  const slices = values.map((row, index) => {
    const start = position;
    position += row.value / total * 2 * Math.PI;
    const detail = unit === '%' ? `${row.cause}：${row.value}%` : `${row.cause}：${row.value} ${unit}（${(row.value / total * 100).toFixed(1)}%）`;
    const attrs = `fill="${colors[index % colors.length]}" tabindex="0" role="img" aria-label="${escapeHTML(detail)}"`;
    if (values.length === 1) return `<circle cx="100" cy="100" r="100" ${attrs}><title>${escapeHTML(detail)}</title></circle>`;
    const point = angle => `${(100 + 100 * Math.sin(angle)).toFixed(5)} ${(100 - 100 * Math.cos(angle)).toFixed(5)}`;
    const large = position - start > Math.PI ? 1 : 0;
    return `<path d="M 100 100 L ${point(start)} A 100 100 0 ${large} 1 ${point(position)} Z" ${attrs}><title>${escapeHTML(detail)}</title></path>`;
  }).join('');
  const legend = values.map((row, index) => `<li><span class="pie-swatch" style="background:${colors[index % colors.length]}"></span><span>${escapeHTML(row.cause)}</span><strong>${unit === '%' ? escapeHTML(row.value) : (row.value / total * 100).toFixed(1)}%</strong><span>${unit === '%' ? '' : `${escapeHTML(row.value)} ${escapeHTML(unit)}`}</span></li>`).join('');
  return `<div class="causes-chart"><svg class="causes-pie" viewBox="0 0 200 200" aria-label="${escapeHTML(label)}比例，詳細數值見旁邊列表">${slices}</svg><ul class="pie-legend">${legend}</ul></div><p class="note">${unit === '%' ? '將滑鼠移到色塊可查看比例；圓餅按各類比例的合計繪製，四捨五入可能使合計略有差異。' : `將滑鼠移到色塊可查看名稱與數值；百分比以圖中列出的${unit === '人' ? '人數' : '數值'}合計為分母。`}</p>`;
}

function chartHTML(d) {
  const ents = visible().filter(r => r.has), ys = d.years, W = chartWidth(), H = W < 520 ? 280 : 360;
  const m = { l: W < 520 ? 34 : 42, r: 12, t: 12, b: 26 };
  if (!ents.length) return '<div class="empty">所選地區在資料集中皆無觀測值。</div>';
  let mx = 0;
  ents.forEach(r => ys.forEach(y => {
    const s = d.series[r.code];
    const v = Math.max(s.values[y] ?? 0, ents.length === 1 ? (s.ci[y]?.[1] ?? 0) : 0);
    if (v > mx) mx = v;
  }));
  const top = Math.ceil(mx * 1.05) || 1;
  const x = y => m.l + (ys.length > 1 ? (y - ys[0]) / (ys[ys.length - 1] - ys[0]) : .5) * (W - m.l - m.r);
  const yy = v => H - m.b - v / top * (H - m.t - m.b);

  let g = '';
  for (let i = 0; i <= 5; i++) {
    const v = top * i / 5;
    g += `<line x1="${m.l}" x2="${W - m.r}" y1="${yy(v)}" y2="${yy(v)}" stroke="var(--line)"/>` +
         `<text x="${m.l - 6}" y="${yy(v) + 4}" text-anchor="end">${v.toFixed(v < 10 ? 1 : 0)}</text>`;
  }
  const step = Math.max(1, Math.ceil(ys.length / (W < 520 ? 5 : 9)));
  ys.forEach((y, i) => {
    if (i % step === 0 || i === ys.length - 1)
      g += `<text x="${x(y)}" y="${H - 8}" text-anchor="middle">${y}</text>`;
  });

  const paths = ents.map(r => {
    const vals = d.series[r.code].values;
    const p = ys.filter(y => vals[y] != null).map((y, i) => (i ? 'L' : 'M') + x(y).toFixed(1) + ' ' + yy(vals[y]).toFixed(1)).join('');
    return `<path d="${p}" fill="none" stroke="${color(r.name)}" stroke-width="2.2" stroke-linejoin="round" ${r.source ? 'stroke-dasharray="6 4"' : ''}/>`;
  }).join('');

  let band = '';
  if (ents.length === 1) {
    const r = ents[0], ci = d.series[r.code].ci, p = ys.filter(y => ci[y]);
    if (p.length > 1) {
      const up = p.map((y, i) => (i ? 'L' : 'M') + x(y).toFixed(1) + ' ' + yy(ci[y][1]).toFixed(1)).join('');
      const lo = p.slice().reverse().map(y => 'L' + x(y).toFixed(1) + ' ' + yy(ci[y][0]).toFixed(1)).join('');
      band = `<path d="${up}${lo}Z" fill="${color(r.name)}" opacity=".15"/>`;
    }
  }

  const leg = ents.map(r => `<span style="margin-right:14px"><span class="sw" style="display:inline-block;background:${color(r.name)}"></span> ${r.name}</span>`).join('');
  const pct = v => v == null ? '—' : v.toFixed(1) + '%';
  const sum = d.summary.map(s =>
    `<tr><td>${s.name}</td><td>${fmt(s.first)}（${s.first_year}）</td><td>${fmt(s.last)}（${s.last_year}）</td><td>${pct(s.change_pct)}</td><td>${pct(s.cagr_pct)}</td></tr>`).join('');

  return `<div class="chartbox" id="cb"><svg viewBox="0 0 ${W} ${H}" id="sv" role="img" aria-label="新生兒死亡率趨勢圖">${g}${band}${paths}<line id="vl" y1="${m.t}" y2="${H - m.b}" stroke="var(--muted)" stroke-dasharray="3 3" style="display:none"/></svg><div class="tip" id="tip"></div></div>` +
    `<div style="margin-top:6px;font-size:13px">${leg}</div>` +
    (d.missing.length ? `<p class="note">資料集中沒有：${d.missing.join('、')}。</p>` : '') +
    `<div class="tbl" style="max-height:none"><table><thead><tr><th>國家／地區</th><th>起始值</th><th>最新值</th><th>總變化</th><th>年均降幅</th></tr></thead><tbody>${sum}</tbody></table></div>` +
    `<p class="note">單位：每 1,000 名活產。年均降幅＝期間內每年平均下降的百分比。虛線為非 WHO 的官方統計；只選一個 WHO 地區時，陰影為 95% 不確定區間。</p>`;
}

function bindTip(d) {
  const sv = $('sv'), tip = $('tip'), vl = $('vl');
  if (!sv) return;
  const ys = d.years, ents = visible().filter(r => r.has), W = chartWidth(), ml = W < 520 ? 34 : 42, mr = 12;
  const xOf = y => ml + (ys.length > 1 ? (y - ys[0]) / (ys[ys.length - 1] - ys[0]) : .5) * (W - ml - mr);
  sv.onpointermove = e => {
    const r = sv.getBoundingClientRect(), px = (e.clientX - r.left) / r.width * W;
    let best = ys[0], bd = 1e9;
    for (const y of ys) { const dd = Math.abs(xOf(y) - px); if (dd < bd) { bd = dd; best = y; } }
    vl.setAttribute('x1', xOf(best)); vl.setAttribute('x2', xOf(best)); vl.style.display = '';
    tip.innerHTML = '<b>' + best + '</b><br>' + ents.map(en =>
      `<span style="color:${color(en.name)}">●</span> ${en.name}：${fmt(d.series[en.code].values[best])}`).join('<br>');
    tip.style.display = 'block';
    const cb = $('cb').getBoundingClientRect(), left = e.clientX - cb.left + 14;
    tip.style.left = Math.min(left, cb.width - tip.offsetWidth - 4) + 'px';
    tip.style.top = (e.clientY - cb.top + 10) + 'px';
  };
  sv.onpointerleave = () => { tip.style.display = 'none'; vl.style.display = 'none'; };
}

function rankHTML(d) {
  const years = state.meta.years.slice().reverse();
  const rows = d.rows.map((r, i) =>
    `<div class="bar"><span>${i + 1}. ${r.name}</span><span><i class="${state.sel.has(r.name) ? 's' : ''}" style="width:${r.value / d.max * 100}%"></i></span><b>${fmt(r.value)}</b></div><p class="note">${escapeHTML(r.name)}：${escapeHTML(r.source)}；${r.ci ? `95% 不確定區間 ${fmt(r.ci[0])}–${fmt(r.ci[1])}` : '未提供不確定區間'}</p>`).join('');
  return `<label class="t" for="ry" style="margin-top:0">查詢年份</label>` +
    `<select id="ry" style="max-width:160px">${years.map(y => `<option ${y === state.rankYear ? 'selected' : ''}>${y}</option>`).join('')}</select>` +
    `<div style="margin-top:12px">${rows || '<div class="empty">此年份沒有資料</div>'}</div>` +
    `<p class="note">僅比較本站收錄地區，按 ${d.year} 年點估計由低到高排序；深色為左側已勾選的地區。排名不代表差異有統計顯著性；區間重疊時尤其不能僅憑名次判斷。地方官方統計與 WHO 模型估計不完全可比。${d.missing.length ? '此年份無資料：' + d.missing.join('、') + '。' : ''}</p>`;
}

function tableHTML(d) {
  const ents = visible(), ys = state.asc ? d.years : d.years.slice().reverse();
  const cell = (r, y) => {
    const s = d.series[r.code], ci = s?.ci[y];
    return `<td>${fmt(s?.values[y])}${s?.values[y] != null ? `<br><small>${ci ? `95% 區間 ${fmt(ci[0])}–${fmt(ci[1])}` : '無區間'}</small>` : ''}</td>`;
  };
  return `<div class="tbl"><table><thead><tr><th><button id="ys" style="all:unset;cursor:pointer" aria-label="切換年份排序">年份 ${state.asc ? '▲' : '▼'}</button></th>${ents.map(r => `<th>${r.name}</th>`).join('')}</tr></thead>` +
    `<tbody>${ys.map(y => `<tr><td>${y}</td>${ents.map(r => cell(r, y)).join('')}</tr>`).join('')}</tbody></table></div>` +
    `<p class="note">單位：每 1,000 名活產；區間為 95% 不確定區間；「—」表示資料集無此觀測值。台灣、澳門為地方官方統計，與 WHO 模型估計不完全可比。</p>`;
}

function escapeHTML(value) {
  return String(value ?? '').replace(/[&<>"']/g, char => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
  }[char]));
}

function matchingRecommendations(items, query) {
  const q = query.trim().toLocaleLowerCase();
  return items.filter(item => !q || [item.title, item.summary, ...item.keywords]
    .join(' ').toLocaleLowerCase().includes(q));
}

// 顯示已完成的獨立研究；缺少對應研究時，明確說明資料尚未完成。
function researchedRecommendationHTML(item) {
  const research = item.researched_recommendation;
  if (!research) {
    const message = item.generated_sentence
      ? '此國家、年份及面向的獨立研究尚未完成；以下提供通用查核方向。'
      : '選擇國家與年份後，查看是否已有獨立研究建議。';
    return `<section class="rec-country-wording">
      <h4>國家／年份研究建議</h4>
      <p>${message}</p>
    </section>`;
  }

  const sources = research.sources.map(source =>
    `<a href="${escapeHTML(source.url)}" target="_blank" rel="noopener noreferrer">${escapeHTML(source.title)}</a>`
  ).join(' · ');
  return `<section class="rec-country-wording" aria-label="國家年份研究建議">
    <h4>國家／年份研究建議</h4>
    <p><strong>資料：</strong>${escapeHTML(research.finding)}</p>
    <p><strong>建議：</strong>${escapeHTML(research.proposal)}</p>
    <p class="note">本站依上述資料與所列指引提出查核建議；若指引晚於資料年份，屬回顧應用，並非聲稱該年已實施。</p>
    <p class="note">${sources}</p>
  </section>`;
}

function countrySolutionHTML(item) {
  const solution = item.country_solution;
  if (!solution) return '';
  const specific = solution.specific;
  const caseHTML = specific ? `<section><h5>同資料年查核方案</h5>
    <p>${escapeHTML(specific.finding)}</p><ul>${specific.actions.map(action => `<li>${escapeHTML(action)}</li>`).join('')}</ul>
    <p class="note">此方案依下列來源的同資料年指標與主題行動組合；不是逐筆獨立研究或已證實的當地缺口。調查年不等於單年觀測。</p>
    <ul>${specific.evidence.map(row => `<li>${escapeHTML(row.indicator_name)}：${escapeHTML(row.value)}${escapeHTML(row.unit)} · ${escapeHTML(row.data_kind === 'survey' ? '調查期間資料' : row.data_kind === 'official_estimate' ? '官方估計' : '官方資料')} · ${escapeHTML(row.reference_period || row.year)}${row.period_note ? ` · ${escapeHTML(row.period_note)}` : ''}${row.method_note ? ` · ${escapeHTML(row.method_note)}` : ''} · <a href="${escapeHTML(row.source_url)}" target="_blank" rel="noopener noreferrer">${escapeHTML(row.source_title)}</a></li>`).join('')}</ul></section>` : '<p>此國家、年份及面向尚無同資料年專屬查核方案，待查。</p>';
  const evidence = solution.evidence.map(row => `<li><strong>${escapeHTML(row.indicator_name)}</strong>：${escapeHTML(row.value)}${escapeHTML(row.unit)} · ${escapeHTML(row.kind_label)} · ${escapeHTML(row.status_label)}${row.reference_period ? ` · 參考期間 ${escapeHTML(row.reference_period)}` : ''} · <a href="${escapeHTML(row.source_url)}" target="_blank" rel="noopener noreferrer">${escapeHTML(row.source_title)}</a>${row.definition ? `<br><small>${escapeHTML(row.definition)}</small>` : ''}</li>`).join('');
  return `<section class="rec-country-wording" aria-label="所選國家年份解決方案">
    <h4>${escapeHTML(state.meta.regions.find(r => r.code === solution.country_code)?.name || solution.country_code)} · ${escapeHTML(solution.year)} 解決方案</h4>
    ${caseHTML}
    <p class="note">${escapeHTML(solution.notice)}</p>
    <ul>${solution.actions.map(action => `<li>${escapeHTML(action)}</li>`).join('')}</ul>
    <p>${escapeHTML(solution.evidence_notice)}</p>${evidence ? `<ul>${evidence}</ul>` : ''}
  </section>`;
}

function recommendationCards(items, query) {
  const filtered = matchingRecommendations(items, query);
  if (!filtered.length) return '<div class="empty">沒有符合關鍵詞的建議，請試試「早產」、「感染」或「追蹤」。</div>';

  return filtered.map(item => `<article class="rec-card panel">
    <p class="rec-category">${escapeHTML(item.category)}</p>
    <h3>${escapeHTML(item.title)}</h3>
    <p>${escapeHTML(item.summary)}</p>
    <div class="rec-keywords" aria-label="改善關鍵詞">${item.keywords.map(word => `<span class="keyword">${escapeHTML(word)}</span>`).join('')}</div>
    ${researchedRecommendationHTML(item)}
    ${countrySolutionHTML(item)}
    <section class="rec-country-wording" aria-label="國家與年份建議說詞">
      <h4>國家／年份建議說詞</h4>
      <p>${item.generated_sentence ? escapeHTML(item.generated_sentence) : '選擇國家與年份後，顯示這個改善方向的建議說詞。'}</p>
      <p class="note">說詞依本站建議範本與可取得的資料組成；請依資料年份及來源判讀。</p>
    </section>
    ${recommendationEvidenceHTML(item.evidence)}
    <h4>建議行動</h4>
    <ul>${item.actions.map(action => `<li>${escapeHTML(action)}</li>`).join('')}</ul>
    <div class="rec-indicators"><strong>可搭配查證的在地指標</strong><ul>${item.indicators.map(indicator => `<li>${escapeHTML(indicator)}</li>`).join('')}</ul></div>
    <p class="rec-sources"><strong>指引來源：</strong>${item.sources.map(source => `<a href="${escapeHTML(source.url)}" target="_blank" rel="noopener noreferrer">${escapeHTML(source.title)}</a>`).join(' · ')}</p>
  </article>`).join('');
}

function evidenceStatusClass(status) {
  if (status === 'same_year') return 'same-year';
  if (status === 'reference_year') return 'reference-year';
  if (status === 'pending') return 'pending';
  return 'unselected';
}

function recommendationEvidenceHTML(evidence) {
  if (!evidence?.length) return '';
  if (evidence.every(item => item.status === 'unselected')) {
    return '<div class="rec-evidence"><strong>WHO 國家／年份資料</strong><p>選擇國家與年份後，顯示此方向可配對的資料；目前尚未選擇。</p></div>';
  }
  return `<section class="rec-evidence" aria-label="WHO 國家指標情境">
    <h4>國家／年份證據</h4>
    ${evidence.map(item => {
      const observation = item.observation;
      const value = observation
        ? `<p class="evidence-value"><strong>${escapeHTML(observation.indicator_name)}：</strong>${escapeHTML(observation.value)}${escapeHTML(observation.unit)} <span>（${escapeHTML(observation.observed_year)}）</span></p>`
        : '';
      const source = observation
        ? `<p class="evidence-source"><a href="${escapeHTML(observation.source_url)}" target="_blank" rel="noopener noreferrer">${escapeHTML(observation.source_title)}</a></p>`
        : '';
      const definition = observation
        ? `<details><summary>指標定義與限制</summary><p>${escapeHTML(observation.definition)}</p></details>`
        : '';
      return `<div class="evidence-item">
        <div class="evidence-heading"><strong>${escapeHTML(item.label)}</strong><span class="evidence-badge ${evidenceStatusClass(item.status)}">${escapeHTML(item.status_label)}</span></div>
        ${value}<p>${escapeHTML(item.analysis)}</p>${source}${definition}
      </div>`;
    }).join('')}
  </section>`;
}

function evidenceSummaryHTML(data) {
  const selected = data.country && data.year;
  const dimensions = data.evidence_dimensions || [];
  const snapshot = data.country_indicator_snapshot;
  const badges = dimensions.map(item => `<span class="dimension-status"><span>${escapeHTML(item.label)}</span><b class="evidence-badge ${evidenceStatusClass(item.status)}">${escapeHTML(item.status_label)}</b></span>`).join('');
  const selectionText = selected
    ? `目前選擇：${escapeHTML(data.country.name)}・${escapeHTML(data.year)}。只有觀測年份相同才標示「同年資料支持」；其他年份會標示實際資料年。`
    : '選擇國家與年份後，系統會配對 WHO 可取得的國家指標；資料缺漏會標示「待查」，不會當作照護不足。';
  const source = snapshot
    ? `<p class="evidence-snapshot">${escapeHTML(snapshot.record_count)} 筆觀測／${escapeHTML(snapshot.country_count)} 個國家 · <a href="${escapeHTML(snapshot.source_url)}" target="_blank" rel="noopener noreferrer">${escapeHTML(snapshot.source_title)}</a></p>`
    : '';
  return `<section class="rec-context" aria-live="polite">
    <h3>WHO 國家／年份指標情境</h3>
    <p>${selectionText}</p>
    <div class="dimension-statuses">${badges}</div>
    ${source}
    <p class="note">此處摘要使用接生覆蓋資料；醫療機構衛生、產後照護與其他指標請見「官方資料」分頁。國家層級數值不能單獨判斷死亡原因。</p>
  </section>`;
}

function generatedSentenceContentHTML(data) {
  if (!data.country_year_context) {
    return '<p class="sentence-empty">選擇國家與年份後，系統會依該年度資料和各改善面向的關鍵詞組成情境句。</p>';
  }
  const items = matchingRecommendations(data.recommendations, state.recQuery)
    .filter(item => item.generated_sentence);
  if (!items.length) return '<p class="sentence-empty">沒有符合搜尋關鍵詞的情境句。</p>';

  return `<p class="country-year-context">${escapeHTML(data.country_year_context)}</p>
    <ol class="generated-sentence-list">${items.map(item => {
      const keywords = (item.sentence_keywords || []).map(word => `<span class="keyword">${escapeHTML(word)}</span>`).join('');
      const badges = (item.sentence_evidence || []).map(evidence =>
        `<span class="evidence-badge ${evidenceStatusClass(evidence.status)}">${escapeHTML(evidence.status_label)}</span>`
      ).join('');
      const sources = (item.sentence_sources || []).map(source =>
        `<a href="${escapeHTML(source.url)}" target="_blank" rel="noopener noreferrer">${escapeHTML(source.title)}（${escapeHTML(source.observed_year)}）</a>`
      ).join(' · ');
      return `<li class="generated-sentence-item">
        <strong>${escapeHTML(item.category)}</strong>
        <p>${escapeHTML(item.generated_sentence)}</p>
        <div class="rec-keywords" aria-label="此句使用的關鍵詞">${keywords}</div>
        <div class="sentence-evidence-badges">${badges}</div>
        ${sources ? `<p class="sentence-sources">WHO 國家資料：${sources}</p>` : ''}
      </li>`;
    }).join('')}</ol>
    <p class="note">情境句用來整理查證方向；新生兒死亡率與服務指標本身不能證明死因。</p>`;
}

function sentenceAndSdgHTML(data) {
  const definition = data.sdg_definition;
  const target = definition.target;
  return `<div class="sentence-sdg-layout">
    <section class="sentence-panel" aria-live="polite">
      <h3>國家／年份關鍵詞情境句</h3>
      <div id="generated-sentence-content">${generatedSentenceContentHTML(data)}</div>
    </section>
    <aside class="sdg-meaning" aria-label="SDG 3.2.2 指標意義">
      <p class="sdg-indicator">${escapeHTML(definition.indicator)}</p>
      <h3>${escapeHTML(definition.title)}</h3>
      <p>${escapeHTML(definition.definition)}</p>
      <p class="sdg-unit">單位：${escapeHTML(definition.unit)}</p>
      <div class="sdg-target"><strong>${escapeHTML(target.year)} 年目標參考</strong><p>${escapeHTML(target.description)}</p><b>≤ ${escapeHTML(target.value)} / 1,000</b></div>
      <a href="${escapeHTML(definition.source_url)}" target="_blank" rel="noopener noreferrer">${escapeHTML(definition.source_title)}</a>
    </aside>
  </div>`;
}

function filteredBankTopics(bank) {
  const query = state.bankQuery.trim().toLocaleLowerCase();
  return bank.topics.filter(topic => !state.bankTopic || topic.id === state.bankTopic)
    .map(topic => {
      const common = [topic.title, ...topic.keywords].join(' ');
      const questions = topic.questions.filter(question => !query || [common, question.prompt,
        question.metric.name, question.action, ...question.keywords].join(' ').toLocaleLowerCase().includes(query));
      return { ...topic, questions };
    }).filter(topic => topic.questions.length);
}

function bankResultsHTML(bank) {
  const topics = filteredBankTopics(bank);
  const count = topics.reduce((total, topic) => total + topic.questions.length, 0);
  if (!count) return '<p class="empty" role="status">沒有符合的查核題，請調整關鍵詞或改善面向。</p>';
  return `<p class="bank-result-count" role="status">顯示 ${topics.length} 個面向、${count} 道查核題</p>
    <div class="bank-topic-list">${topics.map(topic => {
      const sameYear = topic.questions.filter(q => q.status.startsWith('same_year')).length;
      return `<details class="bank-topic" ${state.bankQuery || state.bankTopic ? 'open' : ''}>
        <summary><span><strong>${escapeHTML(topic.title)}</strong><small>${topic.questions.length} 道查核題${sameYear ? ` · ${sameYear} 道有同年資料` : ''}</small></span><span class="bank-expand" aria-hidden="true">＋</span></summary>
        <div class="bank-topic-body">
          <div class="rec-keywords">${topic.keywords.map(word => `<span class="keyword">${escapeHTML(word)}</span>`).join('')}</div>
          <ol class="bank-questions">${topic.questions.map(question => {
            const observation = question.observation;
            const statusClass = question.status === 'same_year_gap' || question.status === 'answer_no' ? 'coverage-gap'
              : question.status === 'same_year_met' || question.status === 'answer_yes' ? 'same-year' : evidenceStatusClass(question.status);
            return `<li>
              <div class="bank-question-heading"><h4>${escapeHTML(question.prompt)}</h4><span class="evidence-badge ${statusClass}">${escapeHTML(question.status_label)}</span></div>
              <p class="bank-sentence">${escapeHTML(question.sentence)}</p>
              ${question.binary_answer ? `<p class="bank-observation">答案來源：<a href="${escapeHTML(question.binary_answer.source_url)}" target="_blank" rel="noopener noreferrer">${escapeHTML(question.binary_answer.source_title)}</a>（${escapeHTML(question.binary_answer.year)}）</p>` : ''}
              <div class="rec-keywords" aria-label="本題關鍵詞">${question.keywords.map(word => `<span class="keyword">${escapeHTML(word)}</span>`).join('')}</div>
              ${observation ? `<p class="bank-observation">${observation.data_kind === 'official_estimate' ? '官方估計值' : observation.data_kind === 'survey' ? '調查期資料值' : '資料值'}：${escapeHTML(observation.value)}${escapeHTML(observation.unit)}（${escapeHTML(observation.year)}） · <a href="${escapeHTML(observation.source_url)}" target="_blank" rel="noopener noreferrer">${escapeHTML(observation.source_title)}</a></p>` : ''}
              <details class="bank-rule"><summary>所需資料與條件改善行動</summary>
                <p><strong>所需指標：</strong>${escapeHTML(question.metric.name)}（${escapeHTML(question.metric.unit)}）。</p>
                <p><strong>查核參考：</strong>${escapeHTML(question.metric.reference_value)}% 完整覆蓋，為本站查核參考；依各題分母判讀，不是 WHO 統一門檻。</p>
                <p><strong>查證有覆蓋差距時：</strong>${escapeHTML(question.action)}</p>
                <p><strong>完整覆蓋時：</strong>${escapeHTML(question.maintain)}</p>
                <p>${escapeHTML(question.scope_note)}</p>
                ${question.source_url ? `<p><a href="${escapeHTML(question.source_url)}" target="_blank" rel="noopener noreferrer">本題官方指標定義</a></p>` : ''}
              </details>
            </li>`;
          }).join('')}</ol>
          <p class="bank-sources">題目整理依據：${topic.sources.map(source => `<a href="${escapeHTML(source.url)}" target="_blank" rel="noopener noreferrer">${escapeHTML(source.title)}</a>`).join(' · ')}</p>
        </div>
      </details>`;
    }).join('')}</div>`;
}

function officialConditionsHTML(bank) {
  const coverage = bank.data_coverage || {};
  const indicators = bank.context_indicators || [];
  const coverageText = coverage.record_count
    ? `本次收錄 ${coverage.country_count} 個國家／地區、${coverage.indicator_count} 項指標，共 ${coverage.record_count} 筆資料。`
    : '';
  return `<section class="official-conditions" aria-label="官方資料">
    <h4>官方資料</h4><p>${escapeHTML(coverageText)}</p>
    <p class="note">WHO 死亡率快照取得日期：${escapeHTML((state.meta.mortality_snapshot?.retrieved_at || '').slice(0, 10) || '未記錄')}；這不是各資料的統計年份，也不代表台灣、澳門地方統計的更新時間。地方資料發布及取得日期：尚未記錄。<a href="https://data.who.int/indicators/i/A4C49D3" target="_blank" rel="noopener noreferrer">WHO 指標與方法</a></p>
    <p class="note">每國每年可取得的指標不同；調查年可能涵蓋前幾年的出生個案，官方估計年也不等於當年實地調查。出生體重與早產比例為出生結果資料，未拿來作100%服務覆蓋比較。</p>
    ${!indicators.length ? '<p>選擇國家與年份後，顯示已收錄的指標與實際資料年。</p>' : `<p class="note">所選國家／地區共收錄 ${bank.country_data_count} 筆；下列每項配對所選年，無同年資料時列出最近資料年。</p>
      <div class="official-indicator-grid">${indicators.map(item => `<article class="official-indicator">
        <strong>${escapeHTML(item.indicator_name)}</strong>
        <p class="official-value">${escapeHTML(item.value)}${escapeHTML(item.unit)}</p>
        <p>${escapeHTML(item.kind_label)} · ${escapeHTML(item.status_label)}</p>
        ${item.lower_bound != null && item.upper_bound != null ? `<p class="note">來源區間：${escapeHTML(item.lower_bound)}–${escapeHTML(item.upper_bound)}</p>` : ''}
        <details><summary>資料範圍與來源</summary>
          ${item.reference_period ? `<p>參考期間：${escapeHTML(item.reference_period)}</p>` : ''}
          ${item.underlying_source_year ? `<p>估計所據來源年：${escapeHTML(item.underlying_source_year)}</p>` : ''}
          ${[item.period_note, item.method_note, item.definition, item.reference_period_description, item.source_notes, item.notes].filter(Boolean).map(note => `<p>${escapeHTML(note)}</p>`).join('')}
          ${item.model_predicted_without_eligible_location_input ? '<p>此為模型推估；來源未納入符合模型條件的當地輸入資料。</p>' : ''}
          <p><a href="${escapeHTML(item.source_url)}" target="_blank" rel="noopener noreferrer">${escapeHTML(item.source_title)}</a></p>
          ${item.source_workbook_url ? `<p><a href="${escapeHTML(item.source_workbook_url)}" target="_blank" rel="noopener noreferrer">估計所據來源工作簿</a></p>` : ''}
          ${item.metadata_url ? `<p><a href="${escapeHTML(item.metadata_url)}" target="_blank" rel="noopener noreferrer">官方指標定義</a></p>` : ''}
        </details>
      </article>`).join('')}</div>`}
  </section>`;
}

function questionBankHTML(bank) {
  return `<section class="question-bank" aria-label="改善條件關鍵詞題庫">
    <div class="bank-title"><h3>改善條件關鍵詞題庫</h3><span>${bank.topics.length} 個面向 · ${escapeHTML(bank.question_count)} 道查核題</span></div>
    <p class="bank-context">${escapeHTML(bank.range_context)}</p>
    <div class="bank-bands" aria-label="本站死亡率查核區間">${bank.bands.map(band => `<span class="bank-band ${bank.band?.id === band.id ? 'active' : ''}">${escapeHTML(band.label)}${bank.band?.id === band.id ? ' · 目前區間' : ''}</span>`).join('')}</div>
    <p class="bank-unit">區間單位：每 1,000 名活產。分類使用未四捨五入的死亡率。</p>
    <details class="bank-method"><summary>區間與條件判讀方式</summary><p>${escapeHTML(bank.range_notice)}</p><p>${escapeHTML(bank.coverage_notice)}</p><p>同年資料才比較條件；跨年只作參考，缺值標示待查。各面向的排列是本站查核順序，不代表該國的死因或改善優先級。</p></details>
    ${officialConditionsHTML(bank)}
    <div class="bank-toolbar">
      <div><label class="t" for="bank-search">搜尋題目或關鍵詞</label><input id="bank-search" type="search" value="${escapeHTML(state.bankQuery)}" placeholder="例如：醫院衛生、洗手、產後" aria-label="搜尋條件題庫"></div>
      <div><label class="t" for="bank-topic">改善面向</label><select id="bank-topic"><option value="">全部面向</option>${bank.topics.map(topic => `<option value="${escapeHTML(topic.id)}" ${state.bankTopic === topic.id ? 'selected' : ''}>${escapeHTML(topic.title)}</option>`).join('')}</select></div>
    </div>
    <div id="bank-results">${bankResultsHTML(bank)}</div>
  </section>`;
}

function recommendationsHTML(data) {
  const matchCount = matchingRecommendations(data.recommendations, state.recQuery).length;
  const countText = state.recQuery ? `找到 ${matchCount} 個改善方向` : `共 ${matchCount} 個改善方向`;

  return `<section class="rec-results">
      <div class="rec-intro"><h2>建議改善方向</h2><p>${escapeHTML(data.notice)}</p></div>
      ${evidenceSummaryHTML(data)}
      <label class="t" for="rec-search">搜尋關鍵詞</label>
      <input id="rec-search" type="search" value="${escapeHTML(state.recQuery)}" placeholder="例如：早產、感染、產後訪視" aria-label="搜尋改善方向與關鍵詞">
      <p class="rec-count" id="rec-count" aria-live="polite">${countText}</p>
      <div class="rec-list" id="rec-list">${recommendationCards(data.recommendations, state.recQuery)}</div>
      ${sentenceAndSdgHTML(data)}
      <p class="note">本頁提供政策與服務改善方向，不是臨床診斷或個別醫療建議。實際優先次序應依當地死因與照護覆蓋資料決定。</p>
    </section>`;
}

function recommendationYearOptions(years) {
  const placeholder = `<option value="" ${state.recYear === '' ? 'selected' : ''}>未選擇</option>`;
  return placeholder + years.slice().reverse()
    .map(year => `<option value="${year}" ${String(year) === String(state.recYear) ? 'selected' : ''}>${year}</option>`).join('');
}

function updateRecommendationContext(data) {
  const indicator = data.indicator;
  const selected = regions().find(item => item.code === state.recCode);
  const hasYear = Boolean(state.recCode && state.recYear);
  const targetText = !hasYear ? '選擇國家與年份後顯示比較'
    : data.comparison === 'at_or_below' ? '不高於目標參考值'
    : data.comparison === 'above' ? '高於目標參考值' : '此年無可用觀測值';
  $('rec-metric-label').textContent = state.recYear
    ? `新生兒死亡率・${state.recYear}` : '新生兒死亡率';
  $('rec-rate').textContent = hasYear && indicator.value != null ? fmt(indicator.value) : '—';
  $('rec-ci').textContent = hasYear
    ? indicator.ci
      ? `95% 不確定區間 ${fmt(indicator.ci[0])}–${fmt(indicator.ci[1])}`
      : '此資料沒有不確定區間'
    : !state.recCode ? '選擇國家和年份後顯示指標。'
    : selected?.data_years.length ? `已選擇${selected.name}，請選擇年份。`
    : `${selected?.name || '此地區'}沒有可用指標資料。`;
  $('rec-target').innerHTML = `SDG 2030 參考值：${data.target.value} / 1,000<br>${targetText}`;
  $('rec-source-note').textContent = hasYear ? indicator.source_note
    : !state.recCode ? '尚未選擇國家與年份；右側建議可先瀏覽。'
    : selected?.data_years.length ? `已選擇${selected.name}；選擇年份後顯示死亡率資料。`
    : `${selected?.name || '此地區'}無指標資料；仍可參考通用建議。`;
}

function drawRecommendationControls() {
  const countryOptions = ['<option value="">未選擇</option>']
    .concat(regions().map(item => `<option value="${escapeHTML(item.code)}">${escapeHTML(item.name)}${item.data_years.length ? '' : '（無指標資料）'}</option>`));
  $('rec-country').innerHTML = countryOptions.join('');
  $('rec-country').value = state.recCode;
  drawRecommendationCountryList();
  updateRecommendationYearOptions();
}

function drawRecommendationCountryList() {
  const search = $('rec-country-search').value.trim().toLowerCase();
  const selected = regions().find(item => item.code === state.recCode);
  $('rec-country-label').textContent = selected ? selected.name : '未選擇';
  $('rec-country-list').innerHTML = regions()
    .filter(item => (state.tab !== 'causes' || $('development').value === 'all' || developmentGroup(item.code) === $('development').value) && (item.name.toLowerCase().includes(search) || item.code.toLowerCase().includes(search)))
    .map(item => `<label><input type="radio" name="rec-country-choice" value="${escapeHTML(item.code)}" ${state.recCode === item.code ? 'checked' : ''}><span class="sw" style="background:${state.recCode === item.code ? color(item.name) : '#9db4be'}"></span><span>${escapeHTML(item.name)}${item.data_years.length ? '' : '（無指標資料）'}</span></label>`)
    .join('') || '<div class="empty">沒有符合的結果</div>';
}

function updateProvinceOptions() {
  const items = state.provinces[state.recCode] || [];
  $('province').innerHTML = '<option value="">全部</option>' + items.map(item => `<option value="${escapeHTML(item.id)}">${escapeHTML(item.name)}</option>`).join('');
  $('province').disabled = !state.recCode || !items.length;
  $('province-note').firstChild.textContent = !state.recCode ? '先選擇國家／地區。' : items.length ? '僅部分省份及年份有死因資料。' : '此地區目前沒有行政區清單。';
}

function updateRecommendationYearOptions() {
  const selected = regions().find(item => item.code === state.recCode);
  const availableYears = selected ? state.meta.years : [];
  const select = $('rec-year');
  if (!select) return;
  select.disabled = !state.recCode || availableYears.length === 0;
  select.innerHTML = recommendationYearOptions(availableYears);
  select.value = state.recYear;
}

function markRecommendationContextLoading() {
  const selected = regions().find(item => item.code === state.recCode);
  $('rec-metric-label').textContent = state.recYear ? `新生兒死亡率・${state.recYear}` : '新生兒死亡率';
  $('rec-rate').textContent = '—';
  $('rec-ci').textContent = state.recYear ? '正在載入所選年份資料…'
    : !state.recCode ? '選擇國家和年份後顯示指標。'
    : selected?.data_years.length ? `已選擇${selected.name}，請選擇年份。`
    : `${selected?.name || '此地區'}沒有可用指標資料。`;
  $('rec-target').innerHTML = 'SDG 2030 參考值：12 / 1,000<br>選擇國家與年份後顯示比較';
  $('rec-source-note').textContent = state.recYear ? '正在載入所選國家／年份資料…'
    : !state.recCode ? '尚未選擇國家與年份；右側建議可先瀏覽。'
    : selected?.data_years.length ? `已選擇${selected.name}；選擇年份後顯示死亡率資料。`
    : `${selected?.name || '此地區'}無指標資料；仍可參考通用建議。`;
}

function bindRecommendationSelectionEvents() {
  $('rec-country').onchange = event => {
    state.recCode = event.target.value;
    updateProvinceOptions();
    const country = regions().find(item => item.code === state.recCode);
    state.sel.clear();
    if (country) state.sel.add(country.name);
    drawList();
    drawRecommendationCountryList();
    updateRecommendationYearOptions();
    markRecommendationContextLoading();
    render();
  };
  $('rec-year').onchange = event => {
    if (event.target.value) syncYear(+event.target.value);
    else state.recYear = '';
    markRecommendationContextLoading();
    render();
  };
}

// A single-year choice is shared; the chart retains its starting year.
function syncYear(year) {
  state.rankYear = year;
  state.recYear = String(year);
  state.to = year;
  if (state.from > year) state.from = year;
  $('from').value = state.from;
  $('to').value = state.to;
  updateRecommendationYearOptions();
}

function syncCountryFromChart() {
  const selected = visible();
  state.recCode = selected.length === 1 ? selected[0].code : '';
  updateProvinceOptions();
  $('rec-country').value = state.recCode;
  drawRecommendationCountryList();
  updateRecommendationYearOptions();
}

function bindRecommendationEvents(data) {
  bindRecommendationSelectionEvents();
  if ($('bank-search')) $('bank-search').oninput = event => {
    state.bankQuery = event.target.value;
    $('bank-results').innerHTML = bankResultsHTML(data.question_bank);
  };
  if ($('bank-topic')) $('bank-topic').onchange = event => {
    state.bankTopic = event.target.value;
    $('bank-results').innerHTML = bankResultsHTML(data.question_bank);
  };
  $('rec-search').oninput = event => {
    state.recQuery = event.target.value;
    const matchCount = matchingRecommendations(data.recommendations, state.recQuery).length;
    $('rec-count').textContent = state.recQuery ? `找到 ${matchCount} 個改善方向` : `共 ${matchCount} 個改善方向`;
    $('generated-sentence-content').innerHTML = generatedSentenceContentHTML(data);
    $('rec-list').innerHTML = recommendationCards(data.recommendations, state.recQuery);
  };
}

// ── 事件 ─────────────────────────────────────────
function bindEvents() {
  $('development').onchange = () => {
    const group = $('development').value;
    if (group !== 'all' && state.recCode && developmentGroup(state.recCode) !== group) {
      $('rec-country').value = '';
      $('rec-country').dispatchEvent(new Event('change'));
    }
    drawRecommendationCountryList();
  };
  $('province').onchange = render;
  const dp = $('ddp'), db = $('dd'), tog = o => { dp.hidden = !o; db.setAttribute('aria-expanded', o); };
  const recPanel = $('rec-country-panel'), recButton = $('rec-country-button');
  const showRec = open => { recPanel.hidden = !open; recButton.setAttribute('aria-expanded', String(open)); };
  recButton.onclick = () => { showRec(recPanel.hidden); if (!recPanel.hidden) $('rec-country-search').focus(); };
  $('rec-country-search').oninput = drawRecommendationCountryList;
  $('rec-country-list').onchange = event => { $('rec-country').value = event.target.value; $('rec-country').dispatchEvent(new Event('change')); showRec(false); recButton.focus(); };
  $('rec-country-clear').onclick = () => { $('rec-country').value = ''; $('rec-country').dispatchEvent(new Event('change')); showRec(false); recButton.focus(); };
  document.addEventListener('click', event => { if (!$('rec-country-wrap').contains(event.target)) showRec(false); });
  document.addEventListener('keydown', event => { if (event.key === 'Escape' && !recPanel.hidden) { showRec(false); recButton.focus(); } });
  $('clist').onchange = e => { e.target.checked ? state.sel.add(e.target.value) : state.sel.delete(e.target.value); syncCountryFromChart(); drawList(); render(); };
  $('q').oninput = drawList;
  $('all').onclick = () => { regions().forEach(r => state.sel.add(r.name)); syncCountryFromChart(); drawList(); render(); };
  $('none').onclick = () => { state.sel.clear(); syncCountryFromChart(); drawList(); render(); };
  $('from').onchange = () => { state.from = +$('from').value; if (state.from > state.to) syncYear(state.from); render(); };
  $('to').onchange = () => { syncYear(+$('to').value); render(); };
  $('csv').onclick = () => {                      // CSV 由 Python 產生
    const a = document.createElement('a');
    a.href = '/api/export.csv?' + query(); a.download = 'unicef-neonatal-mortality.csv'; a.click();
  };
  document.querySelectorAll('[data-tab]').forEach(b => b.onclick = () => { state.tab = b.dataset.tab; if (state.tab === 'causes') { $('development').value = 'all'; updateProvinceOptions(); } drawRecommendationCountryList(); render(); });
  db.onclick = () => { tog(dp.hidden); if (!dp.hidden) $('q').focus(); };
  document.addEventListener('click', e => { if (!$('ddw').contains(e.target)) tog(false); });
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && !dp.hidden) { tog(false); db.focus(); } });
  let lastW = 0, rt;
  window.addEventListener('resize', () => {
    clearTimeout(rt);
    rt = setTimeout(() => {
      const w = $('view').clientWidth;
      if (w !== lastW) { lastW = w; if (state.meta && state.tab === 'chart' && state.sel.size) render(); }
    }, 120);
  });
}

async function init() {
  try {
    state.meta = await getJSON('/api/meta');
  } catch (e) {
    $('status').textContent = '無法連線到後端，請先執行 python server.py。';
    $('view').innerHTML = '<div class="empty err">無法連線到 Python 後端。</div>';
    return;
  }
  try { state.provinces = await getJSON('/provinces.json'); } catch (e) { state.provinces = {}; }
  try { state.provincialCauses = await getJSON('/provincial-causes.json'); } catch (e) { state.provincialCauses = {}; }
  const ys = state.meta.years;
  state.from = ys[0]; state.to = ys[ys.length - 1]; state.rankYear = state.meta.rank_year;
  state.recCode = '';
  state.recYear = '';
  for (const id of ['from', 'to']) $(id).innerHTML = ys.slice().reverse().map(y => `<option>${y}</option>`).join('');
  $('from').value = state.from; $('to').value = state.to;
  $('status').textContent = state.meta.status;
  drawRecommendationControls();
  bindRecommendationSelectionEvents();
  bindEvents(); drawList(); render();
}
init();
