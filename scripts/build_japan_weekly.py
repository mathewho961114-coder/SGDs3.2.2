"""Build national cause-by-week data from Japan MHLW final annual tables."""
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
import sys
sys.path.insert(0, str(ROOT))
from cause_store import read_cause_data, update_cause_data
with (ROOT / 'data' / 'archive' / '各國資料整合.json').open(encoding='utf-8') as source_file:
    source_tables = json.load(source_file)['datasets']['原始檔整理']['japan_source_csv']
labels = {
 1:'腸道感染',2:'敗血症（不含新生兒細菌性敗血症）',3:'麻疹',4:'病毒性肝炎',5:'其他感染及寄生蟲病',
 7:'白血病',8:'其他惡性腫瘤',9:'其他腫瘤',10:'營養不良及營養缺乏',11:'代謝障礙',12:'腦膜炎',
 13:'脊髓性肌肉萎縮症及相關症候群',14:'腦性麻痺',15:'心臟疾病（不含高血壓）',16:'腦血管疾病',
 17:'流感',18:'肺炎',19:'氣喘',20:'疝氣及腸阻塞',21:'肝病',22:'腎衰竭',
 24:'妊娠期及胎兒發育相關障礙',25:'產傷',26:'出生窒息',27:'新生兒呼吸窘迫',28:'周產期肺出血',
 29:'周產期心血管障礙',30:'其他周產期呼吸及心血管障礙',31:'新生兒細菌性敗血症',
 32:'其他周產期感染',33:'胎兒及新生兒出血與血液障礙',34:'其他周產期病態',
 36:'神經系統先天畸形',37:'心臟先天畸形',38:'其他循環系統先天畸形',39:'呼吸系統先天畸形',
 40:'消化系統先天畸形',41:'肌肉骨骼系統先天畸形及變形',42:'其他先天畸形及變形',43:'其他染色體異常',
 44:'嬰兒猝死症候群',45:'其他疾病',47:'交通事故',48:'跌倒或墜落',49:'意外溺水',
 50:'胃內容物或食物吸入造成窒息',51:'其他意外窒息',52:'暴露於煙、火或火焰',
 53:'意外中毒及有害物質暴露',54:'其他意外事故',55:'他殺',56:'其他外因'
}
source_ids = {2007:'000001266674',2008:'000003071262',2009:'000008185402',2010:'000011816911',2011:'000014888150',2012:'000022219938',2013:'000027231618',2014:'000031288527',2015:'000032018590',2016:'000032018791',2017:'000032019193',2018:'000031884011',2019:'000031982828',2020:'000032119401',2021:'000032236020',2022:'000040098377',2023:'000040206214',2024:'000040316582',2025:'000040502614'}
snapshot = {}
for year, source_id in source_ids.items():
    table = source_tables[f'japan_weekly_{year}.csv']['rows']
    assert '死因' in ' '.join(table[1]) and '生存期間' in ' '.join(table[1])
    header_index = next(i for i, row in enumerate(table) if len(row) > 14 and row[3] == '４週未満総数')
    header = table[header_index]
    assert (header[12], header[13], header[14]) in [
        ('１週以上２週未満', '２週以上３週未満', '３週以上４週未満'),
        ('1-2週未満', '2-3週未満', '3-4週未満')]
    number = lambda s: 0 if s.strip() in ('-', '－') else int(s.strip())
    totals_row = table[header_index + 1]
    totals = [number(totals_row[i]) for i in (4,12,13,14)]
    assert sum(totals) == number(totals_row[3])
    rows = []
    seen = set()
    for raw in table[header_index + 2:]:
        if len(raw) < 15 or raw[1].strip() != '総数':
            continue
        match = re.match(r'Ba(\d\d)', raw[0])
        if not match:
            continue
        code = int(match.group(1))
        if code not in labels:
            continue
        assert code not in seen
        seen.add(code)
        weeks = [number(raw[i]) for i in (4,12,13,14)]
        assert sum(weeks) == number(raw[3])
        rows.append({'code':f'Ba{code:02}', 'cause':labels[code], 'value':sum(weeks),
                     'weekly_values':weeks, 'age': '；'.join(f'{a}：{n}' for a,n in zip(('0–6 天','7–13 天','14–20 天','21–27 天'), weeks)),
                     'low':None,'high':None})
    assert seen == set(labels), (year, sorted(set(labels)-seen))
    assert [sum(row['weekly_values'][i] for row in rows) for i in range(4)] == totals
    source = f'https://www.e-stat.go.jp/stat-search/file-download?fileKind=1&statInfId={source_id}'
    snapshot[str(year)] = {
        'source_kind':'JPN_WEEKLY', 'source':source, 'weekly_totals':totals, 'rows':rows,
        'source_note':f'日本厚生勞動省 {year} 年人口動態統計確定數，按死亡時生存週數及嬰兒死因簡單分類，男女合計；細分類互斥，未將父類與子類重複計算。2017 年起採用更新後的 ICD-10 分類，跨年比較時應注意定義可能變動。',
        'age_note':'四組依實際生存期間：0–6、7–13、14–20、21–27 天，來源為日本全國資料，不能當作都道府縣資料。',
        'age_rows':[{'cause':label,'value':value} for label,value in zip(('0–6 天','7–13 天','14–20 天','21–27 天'),totals)],
        'source_links':[{'title':f'日本官方 {year} 年死因與生存期間交叉表（CSV）','url':source}]
    }
update_cause_data('japan', snapshot)






