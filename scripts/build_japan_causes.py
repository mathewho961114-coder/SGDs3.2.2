"""Import e-Stat table 12-22, 2024 provisional annual figures (CP932)."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
source = 'https://www.e-stat.go.jp/stat-search/files?cycle=1&layout=dataset&month=24101212&tclass1=000001053058&tclass2=000001053060&toukei=00450011&tstat=000001028897&year=20240'
names = '北海道 青森県 岩手県 宮城県 秋田県 山形県 福島県 茨城県 栃木県 群馬県 埼玉県 千葉県 東京都 神奈川県 新潟県 富山県 石川県 福井県 山梨県 長野県 岐阜県 静岡県 愛知県 三重県 滋賀県 京都府 大阪府 兵庫県 奈良県 和歌山県 鳥取県 島根県 岡山県 広島県 山口県 徳島県 香川県 愛媛県 高知県 福岡県 佐賀県 長崎県 熊本県 大分県 宮崎県 鹿児島県 沖縄県'.split()
ids = {name: f'JP-{i:02d}' for i, name in enumerate(names, 1)}
labels = {1:'腸道感染',2:'敗血症（不含新生兒細菌性敗血症）',3:'麻疹',4:'病毒性肝炎',5:'其他感染及寄生蟲病',6:'惡性腫瘤',9:'其他腫瘤',10:'營養不良及其他營養缺乏',11:'代謝障礙',12:'腦膜炎',13:'脊髓性肌肉萎縮症及相關症候群',14:'腦性麻痺',15:'心臟疾病（不含高血壓）',16:'腦血管疾病',17:'流感',18:'肺炎',19:'氣喘',20:'疝氣及腸阻塞',21:'肝病',22:'腎衰竭',23:'周產期發生的病態',35:'先天畸形、變形及染色體異常',44:'嬰兒猝死症候群',45:'其他疾病',46:'意外事故',55:'他殺',56:'其他外因'}
out_path = ROOT / 'static/provincial-causes.json'
data = json.loads(out_path.read_text(encoding='utf-8'))
entries = {}
with (ROOT / 'japan_2024_estat.csv').open(encoding='cp932', newline='') as f:
    for row in csv.reader(f):
        if len(row) < 9 or row[1] not in ids:
            continue
        name, kind, raw = row[1], row[2], row[6]
        if kind == '総数':
            entries[ids[name]] = {'total': 0 if raw == '-' else int(raw), 'rows': []}
        elif kind.startswith('Ba') and kind[2:4].isdigit():
            code = int(kind[2:4])
            if code in labels:
                value = 0 if raw == '-' else int(raw)
                if value:
                    entries[ids[name]]['rows'].append({'code':f'Ba{code:02d}', 'cause':labels[code], 'value':value, 'age':'0–27 天（未提供逐週交叉）', 'low':None, 'high':None})
assert len(entries) == 47
for key, item in entries.items():
    assert sum(row['value'] for row in item['rows']) == item['total'], (key, item)
    item.update(status='ok', source_kind='JPN_ESTAT', source=source,
                source_note='日本厚生勞動省人口動態統計 2024 年概數，按居住地統計；新生兒為出生後未滿 4 週。死因按互不重疊的主要類別整理，與其他來源分類不同。',
                age_note='來源只提供新生兒（0–27 天）各死因總數，沒有死因與日齡交叉人數；不能推算各週主要死因。',
                source_links=[{'title':'日本政府統計表 12-22（2024 年概數）', 'url':source}])
    entries[key] = {'2024': item}

shiga_url = 'https://www.pref.shiga.lg.jp/file/attachment/5574781.pdf#page=33'
entries['JP-25']['2023'] = {
    'status':'ok', 'source_kind':'JPN_SHIGA', 'source':shiga_url, 'total':10,
    'rows':[{'cause':'周產期發生的病態','value':6,'age':'0–27 天（未提供逐週交叉）'}, {'cause':'先天畸形、變形及染色體異常','value':4,'age':'0–27 天（未提供逐週交叉）'}],
    'age_rows':[{'cause':'出生後 0–6 天','value':7},{'cause':'出生後 7–27 天','value':3}],
    'source_note':'滋賀縣 2023 年官方統計，10 名新生兒死亡；死因與日齡為分開的統計。',
    'age_note':'0–6 天與 7–27 天總數不含死因交叉，不能用來推算各死因於每週的死亡人數。',
    'source_links':[{'title':'滋賀縣 2023 年健康福祉統計年報表 22', 'url':shiga_url}]
}
data['JPN'] = entries
out_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
