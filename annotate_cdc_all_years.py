import json,sys
from pathlib import Path
p=Path(sys.argv[1])/'死亡原因資料.json';data=json.loads(p.read_text(encoding='utf8'))
for year,row in data['usa'].items():
 if row.get('source_kind')!='USA_MORT_WEEKLY':continue
 row['age_note']='按 CDC 嬰兒日齡分類：0–6、7–13、14–20、21–27 天；0–6 天組可能包含日數未明者，7–13 天組可能包含週數未明者，無法視為每筆精確日齡皆已知。為美國全國資料，無州別。'
p.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')),encoding='utf8')
