from pathlib import Path
p=Path(__file__).parent/'app.js'; s=p.read_text(encoding='utf8')
pos=s.index('function bindChoiceMenu(prefix, selectId) {')
helper='''// Place the current choice over the control, scrolling the list when needed.
function alignMenu(button, panel) {
  const list = panel.querySelector('.clist');
  if (!list) return;
  const chosen = list.querySelector('input:checked')?.closest('label') || list.querySelector('label');
  const rect = button.getBoundingClientRect();
  panel.style.position = 'fixed';
  panel.style.width = `${rect.width}px`;
  panel.style.left = `${Math.max(4, Math.min(rect.left, innerWidth - rect.width - 4))}px`;
  panel.style.top = '0px';
  if (chosen) {
    list.scrollTop = Math.max(0, chosen.offsetTop - list.offsetTop - list.clientHeight / 2 + chosen.offsetHeight / 2);
    const offset = chosen.getBoundingClientRect().top - panel.getBoundingClientRect().top;
    let top = rect.top + (rect.height - chosen.offsetHeight) / 2 - offset;
    const clamped = Math.max(4, Math.min(top, innerHeight - panel.offsetHeight - 4));
    panel.style.top = `${clamped}px`;
    list.scrollTop += clamped - top;
  } else {
    panel.style.top = `${Math.max(4, Math.min(rect.top, innerHeight - panel.offsetHeight - 4))}px`;
  }
}
const menuCleanups = new Map();
'''
s=s[:pos]+helper+s[pos:]
s=s.replace("  const close = () => { panel.hidden = true; button.setAttribute('aria-expanded', 'false'); };\n  button.onclick = () => { const open = panel.hidden; panel.hidden = !open; button.setAttribute('aria-expanded', String(open)); if (open) $(`${prefix}-search`)?.focus(); };", "  menuCleanups.get(prefix)?.();\n  const close = () => { panel.hidden = true; button.setAttribute('aria-expanded', 'false'); };\n  button.onclick = () => { const open = panel.hidden; panel.hidden = !open; button.setAttribute('aria-expanded', String(open)); if (open) { alignMenu(button, panel); $(`${prefix}-search`)?.focus({preventScroll:true}); } };")
s=s.replace("  document.addEventListener('click', event => { if (!wrap.contains(event.target)) close(); });\n  document.addEventListener('keydown', event => { if (event.key === 'Escape' && !panel.hidden) { close(); button.focus(); } });", "  const onOutside = event => { if (!wrap.contains(event.target)) close(); };\n  const onKey = event => { if (event.key === 'Escape' && !panel.hidden) { close(); button.focus(); } };\n  document.addEventListener('click', onOutside); document.addEventListener('keydown', onKey);\n  menuCleanups.set(prefix, () => { document.removeEventListener('click', onOutside); document.removeEventListener('keydown', onKey); });")
s=s.replace("recButton.onclick = () => { showRec(recPanel.hidden); if (!recPanel.hidden) $('rec-country-search').focus(); };", "recButton.onclick = () => { showRec(recPanel.hidden); if (!recPanel.hidden) { alignMenu(recButton, recPanel); $('rec-country-search').focus({preventScroll:true}); } };")
s=s.replace("db.onclick = () => { tog(dp.hidden); if (!dp.hidden) $('q').focus(); };", "db.onclick = () => { tog(dp.hidden); if (!dp.hidden) { alignMenu(db, dp); $('q').focus({preventScroll:true}); } };")
s=s.replace("$('clist').onchange = e => { e.target.checked ? state.sel.add(e.target.value) : state.sel.delete(e.target.value); syncCountryFromChart(); drawList(); render(); };", "$('clist').onchange = e => { e.target.checked ? state.sel.add(e.target.value) : state.sel.delete(e.target.value); syncCountryFromChart(); drawList(); tog(false); db.focus({preventScroll:true}); render(); };")
old="`<select id=\"ry\" style=\"max-width:160px\">${years.map(y => `<option ${y === state.rankYear ? 'selected' : ''}>${y}</option>`).join('')}</select>` +"
new="`<div class=\"dd rank-year-wrap\" id=\"rank-year-wrap\"><button type=\"button\" class=\"btn dbtn\" id=\"rank-year-button\" aria-haspopup=\"true\" aria-expanded=\"false\" aria-controls=\"rank-year-panel\"><span id=\"rank-year-label\"></span><span aria-hidden=\"true\">▾</span></button><div class=\"ddp\" id=\"rank-year-panel\" hidden><div class=\"clist\" id=\"rank-year-list\" role=\"radiogroup\" aria-label=\"選擇排名年份\"></div></div><select id=\"ry\" hidden tabindex=\"-1\" aria-hidden=\"true\">${years.map(y => `<option ${y === state.rankYear ? 'selected' : ''}>${y}</option>`).join('')}</select></div>` +"
assert old in s; s=s.replace(old,new)
s=s.replace("after = () => { $('ry').onchange = e => { syncYear(+e.target.value); render(); }; };", "after = () => { $('ry').onchange = e => { syncYear(+e.target.value); render(); }; bindChoiceMenu('rank-year', 'ry'); };")
old="  document.querySelectorAll('[data-tab]').forEach(b => b.onclick = () => { state.tab = b.dataset.tab; if (state.tab === 'causes') { $('development').value = 'all'; renderChoiceMenu('development', 'development'); updateProvinceOptions(); } drawDetailCountryList(); render(); });"
new="  document.querySelectorAll('[data-tab]').forEach(b => b.onclick = () => switchTab(b.dataset.tab));"
assert old in s; s=s.replace(old,new)
point=s.index('// ── 事件')
transition='''let transitionId = 0;
async function switchTab(tab) {
  if (tab === state.tab) return;
  const id = ++transitionId, view = $('view');
  document.querySelectorAll('.old-view').forEach(el => el.remove());
  const old = view.cloneNode(true);
  old.removeAttribute('id'); old.classList.add('old-view');
  const bounds = view.getBoundingClientRect();
  Object.assign(old.style, {position:'fixed', left:`${bounds.left}px`, top:`${bounds.top}px`, width:`${bounds.width}px`, height:`${bounds.height}px`, overflow:'hidden', pointerEvents:'none', zIndex:'5', background:getComputedStyle(view).backgroundColor});
  document.body.appendChild(old);
  view.style.visibility = 'hidden';
  state.tab = tab;
  if (tab === 'causes') { $('development').value = 'all'; renderChoiceMenu('development', 'development'); updateProvinceOptions(); }
  drawDetailCountryList();
  await render();
  if (id !== transitionId) { old.remove(); return; }
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (!reduce) await old.animate([{opacity:1,transform:'translateY(0)'},{opacity:0,transform:'translateY(-8px)'}], {duration:180,easing:'ease-in',fill:'forwards'}).finished;
  if (id !== transitionId) { old.remove(); return; }
  old.remove(); view.style.visibility = '';
  if (!reduce) view.animate([{opacity:0,transform:'translateY(8px)'},{opacity:1,transform:'translateY(0)'}], {duration:220,easing:'ease-out'});
}

'''
s=s[:point]+transition+s[point:]
p.write_text(s,encoding='utf8')
p=Path(__file__).parent/'style.css'; css=p.read_text(encoding='utf8')
css+='''\n/* Menus align their selected row with the triggering control. */
.ddp{z-index:1000;box-sizing:border-box;max-height:calc(100vh - 8px)}
.ddp .clist{max-height:min(352px,calc(100vh - 160px))}
.rank-year-wrap{max-width:160px}
@supports (corner-shape: squircle){
  .panel,.btn,.ddp,.clist,select,input[type=search],.rec-metric,.hero-definition,.age-unavailable,.week-card,.weekly-list,.rec-context,.official-conditions,.rec-evidence,.sentence-panel,.sdg-meaning,.tip{corner-shape:squircle}
}
'''
p.write_text(css,encoding='utf8')
