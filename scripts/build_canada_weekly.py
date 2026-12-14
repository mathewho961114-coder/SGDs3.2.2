"""Extract mutually exclusive 1997 national cause rows from Statistics Canada's table 8.

Rebuilding reads the preserved table text from PDF資料整合.json.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
import sys
sys.path.insert(0, str(ROOT))
from cause_store import read_cause_data, update_cause_data
SOURCE = 'https://epe.lac-bac.gc.ca/100/202/301/statcan/mortality_summary_tables/0009784F0209XIB.pdf?nodisclaimer=1'
AGE_LABELS = ('0–6 天', '7–13 天', '14–20 天', '21–27 天')
# Rows that overlap their descendants, including the overall total.
PARENTS = {0, 1, 8, 11, 16, 23, 26, 32, 38, 39, 44, 48, 52, 55, 59, 65, 83, 86}
ZH = {2:'百日咳',3:'腦膜炎雙球菌感染',4:'敗血症',5:'人類免疫缺乏病毒感染',6:'其他病毒性疾病',7:'其他感染及寄生蟲病',9:'惡性腫瘤',10:'其他腫瘤',12:'體液、電解質及酸鹼平衡障礙',13:'囊性纖維化',14:'其他內分泌、營養、代謝及免疫疾病',15:'血液及造血器官疾病',17:'腦膜炎',18:'中樞神經系統遺傳及退化疾病',19:'嬰兒腦性麻痺',20:'癲癇及其他腦部疾病',21:'肌肉營養不良及其他肌病',22:'其他神經系統及感覺器官疾病',24:'心肌病',25:'其他循環系統疾病',27:'急性上呼吸道感染',28:'支氣管炎及細支氣管炎',29:'肺炎',30:'流感',31:'其他呼吸系統疾病',33:'胃炎及十二指腸炎',34:'疝氣及腸阻塞',35:'非感染性腸炎及結腸炎',36:'其他消化系統疾病',37:'泌尿生殖系統疾病',40:'無腦症及類似畸形',41:'脊柱裂',42:'先天性腦積水',43:'其他神經系統及眼部先天異常',45:'心球及心臟中隔閉合異常',46:'其他心臟先天異常',47:'其他循環系統先天異常',49:'肺缺如、發育不全及發育異常',50:'其他呼吸系統先天異常',51:'消化系統先天異常',53:'腎缺如及發育異常',54:'其他泌尿生殖系統先天異常',56:'骨營養不良',57:'橫膈膜異常',58:'其他肌肉骨骼系統先天異常',60:'唐氏症',61:'巴陶氏症',62:'愛德華氏症',63:'其他染色體異常',64:'其他先天異常',66:'與本次妊娠無關的母體狀況影響新生兒',67:'母體妊娠併發症影響新生兒',68:'胎盤、臍帶及胎膜併發症影響新生兒',69:'其他待產及分娩併發症影響新生兒',70:'胎兒生長遲緩及營養不良',71:'妊娠期短及低出生體重相關障礙',72:'產傷',73:'子宮內缺氧及出生窒息',74:'呼吸窘迫症候群',75:'其他新生兒呼吸障礙',76:'周產期特有感染',77:'新生兒出血',78:'同種免疫引起的新生兒溶血病及其他周產期黃疸',79:'新生兒內分泌及代謝障礙',80:'新生兒血液疾病',81:'周產期消化系統疾病',82:'其他周產期死因',84:'嬰兒猝死症候群',85:'其他症狀、徵象及不明確病況',87:'機動車事故',88:'火災及火焰事故',89:'意外溺水',90:'吸入或吞入異物導致呼吸道阻塞或窒息',91:'意外機械性窒息',92:'他殺',93:'其他傷害及中毒外因',94:'所有其他死因'}

pdf = json.loads((ROOT / 'data' / 'archive' / '各國資料整合.json').read_text(encoding='utf-8'))['datasets']['原始檔整理']['pdf_documents']
rows = []
for pg in (140,142,144,146,148):
    text = pdf['canada_table8_layout_pages'][str(pg + 1)].split('Number of deaths', 1)[1].split('___________________', 1)[0]
    for line in text.splitlines():
        match = re.match(r'^\s*(.*?)\s+([TMF])\s+((?:[\d,]+|-)(?:\s+(?:[\d,]+|-)){11})\s*$', line)
        if match:
            name, sex, raw = match.groups()
            values = [int(x.replace(',', '')) if x != '-' else 0 for x in raw.split()]
            if sex == 'T':
                rows.append({'parts': [name], 'T': values, 'page': pg + 1})
            else:
                if name: rows[-1]['parts'].append(name)
                rows[-1][sex] = values
        elif rows and re.match(r'^ {10}\S', line):
            rows[-1]['parts'].append(line.strip())
assert len(rows) == 95
for row in rows:
    t, m, f = (row[k] for k in 'TMF')
    assert all(a == b+c for a,b,c in zip(t,m,f)), row
    assert sum(t[2:]) == t[1], row
assert set(ZH) == set(range(len(rows))) - PARENTS
out = []
for index, row in enumerate(rows):
    if index in PARENTS: continue
    t = row['T']; weeks = [sum(t[2:9]), *t[9:12]]
    name = re.sub(r'(?<=\d)-\s+(?=\d)', '-', ' '.join(row['parts']).lstrip('- '))
    out.append({'code':f'CA97-{index:02}', 'cause':ZH[index], 'original_cause':name,
                'value':sum(weeks), 'weekly_values':weeks,
                'age':'；'.join(f'{a}：{n}' for a,n in zip(AGE_LABELS,weeks)), 'low':None, 'high':None})
totals = [sum(rows[0]['T'][2:9]), *rows[0]['T'][9:12]]
assert totals == [1127,115,76,40]
assert [sum(row['weekly_values'][i] for row in out) for i in range(4)] == totals
payload = {'1997': {'source_kind':'CAN_WEEKLY', 'source':SOURCE, 'weekly_totals':totals, 'rows':out,
    'source_note':'加拿大統計局 1997 年全國死亡統計表 8，男女合計，採 ICD-9 選定詳細死因分類；移除與子類重複的彙總列。含省份不詳紀錄。',
    'age_note':'按死亡時生存時間分為 0–6、7–13、14–20、21–27 天；全國數字不得當成省級數字。',
    'age_rows':[{'cause':a,'value':n} for a,n in zip(AGE_LABELS,totals)],
    'source_links':[{'title':'加拿大統計局 1997 年死亡統計，表 8（PDF 第 141–149 頁）','url':SOURCE+'#page=141'}]}}
update_cause_data('canada', payload)
