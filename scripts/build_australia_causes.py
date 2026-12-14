"""Import ABS registration-year state counts and the QFCC pooled natural-death table."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
path = ROOT / 'static/provincial-causes.json'
data = json.loads(path.read_text(encoding='utf-8'))
source = 'https://www.abs.gov.au/statistics/health/causes-death/perinatal-deaths/2025'
packed = json.loads((ROOT / 'data' / 'archive' / '各國資料整合.json').read_text(encoding='utf-8'))
sheet = packed['datasets']['原始檔整理']['australia_perinatal_2025.xlsx']['sheets']['Table 3']
rows = {row_number: dict(cells) for row_number, cells in sheet}
states = {'AU-NSW':9,'AU-VIC':13,'AU-QLD':17,'AU-SA':21,'AU-WA':25,'AU-TAS':29,'AU-NT':33,'AU-ACT':37}
out = {}
for code, rownum in states.items():
    out[code] = {}
    for year in range(2021, 2026):
        value = rows[rownum].get(year - 2019)
        assert isinstance(value, int) and value >= 0, (code, year, value)
        out[code][str(year)] = {
            'status':'ok', 'source_kind':'ABS_STATE', 'source':source, 'total':value, 'rows':[],
            'source_note':f'澳洲統計局 {year} 年死亡登記資料，按母親慣常居住州或領地統計。為保護隱私，小數值經隨機調整；此數據不是逐日或死因明細。',
            'age_note':f'出生後 0–27 天新生兒死亡總數：{value} 人（官方發布數，可能經保密調整）。尚無各週死亡人數及死因交叉資料。',
            'source_links':[{'title':'澳洲統計局周產期死亡統計，表 3', 'url':source}]
        }

qfcc = 'https://www.qfcc.qld.gov.au/sites/default/files/2025-02/QFCC%20Annual%20Report%20Deaths%20of%20children%20and%20young%20people%20QLD%202023-24.pdf#page=27'
groups = [
    ('P00–P96', '周產期發生的病態（P00–P96）', [430,126,111]),
    ('Q00–Q99', '先天畸形及染色體異常（Q00–Q99）', [153,41,39]),
    ('OTHER', '其他疾病及病態', [5,3,16])
]
reference = {
    'status':'ok','source_kind':'QFCC_NATURAL','period':'2019–20 至 2023–24（五年合計）',
    'source':qfcc,'age_totals':[588,170,166],
    'source_note':'昆士蘭州政府五個財政年度的死亡登記合計，僅涵蓋自然死因；不含意外傷害、死因未明或仍待確認的死亡。這是跨年資料，不是所選單一年份。',
    'rows':[{'code':code,'cause':cause,'age_values':ages,'value':sum(ages)} for code,cause,ages in groups]
}
assert sum(r['value'] for r in reference['rows']) == 924
out['AU-QLD']['_periods'] = [reference]
data['AUS'] = out
path.write_text(json.dumps(data, ensure_ascii=False, indent=2),encoding='utf-8')
