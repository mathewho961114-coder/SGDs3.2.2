import csv, hashlib, json, re
from pathlib import Path

root=Path(r'C:\Users\matth\OneDrive\桌面\SGDs3.2.2新生兒死亡率系統')
stage=Path(__file__).parent
existing=json.loads((root/'死亡原因資料.json').read_text(encoding='utf8'))['japan']
labels={r['code']:r['cause'] for r in existing['2007']['rows']}
ids={2002:'000002622563',2006:'000002614018'}
records={}
for year, source_id in ids.items():
    table=list(csv.reader((stage/f'japan{year}.csv').read_text(encoding='cp932').splitlines()))
    h=next(i for i,row in enumerate(table) if len(row)>14 and row[3]=='４週未満総数')
    assert table[h][12:15]==['1-2週未満','2-3週未満','3-4週未満']
    def num(x): return 0 if x.strip() in ('-','－') else int(x.strip().replace(',',''))
    allrow=table[h+1]; totals=[num(allrow[i]) for i in (4,12,13,14)]; assert sum(totals)==num(allrow[3])
    rows=[]
    for i,raw in enumerate(table[h+2:],h+2):
        if len(raw)<15 or raw[1].strip()!='総数': continue
        m=re.match(r'(Ba\d\d)',raw[0]);
        if not m or m.group(1) not in labels: continue
        code=m.group(1); weeks=[num(raw[j]) for j in (4,12,13,14)]
        assert sum(weeks)==num(raw[3]),(year,code)
        for j in (3,4,12,13,14): assert num(raw[j])==num(table[i+1][j])+num(table[i+2][j]),(year,code,j)
        ages=('0–6 天','7–13 天','14–20 天','21–27 天')
        rows.append({'code':code,'cause':labels[code],'value':sum(weeks),'weekly_values':weeks,'age':'；'.join(f'{a}：{n}' for a,n in zip(ages,weeks)),'low':None,'high':None})
    assert len(rows)==len(labels) and len({x['code'] for x in rows})==len(rows)
    assert [sum(x['weekly_values'][i] for x in rows) for i in range(4)]==totals,(year,totals)
    src=f'https://www.e-stat.go.jp/stat-search/file-download?fileKind=1&statInfId={source_id}'
    records[str(year)]={'source_kind':'JPN_WEEKLY','source':src,'weekly_totals':totals,'rows':rows,'source_note':f'日本厚生勞動省 {year} 年人口動態統計確定數，按死亡時生存週數及嬰兒死因簡單分類，男女合計；細分類互斥。','age_note':'四組依實際生存期間：0–6、7–13、14–20、21–27 天，來源為日本全國資料，不能當作都道府縣資料。','age_rows':[{'cause':a,'value':v} for a,v in zip(ages,totals)],'source_links':[{'title':f'日本官方 {year} 年死因與生存期間交叉表','url':src}]}
    print(year,totals,'causes',len(rows))
obj={'format':'japan-neonatal-weekly-v1','country_code':'JPN','years':records,'note':'日本厚生勞動省資料；依檔名規則存放，並非 WHO 資料。'}
b=json.dumps(obj,ensure_ascii=False,separators=(',',':')).encode(); assert len(b)<25000000
(stage/'WHO新生兒資料-26.json').write_bytes(b)
i=json.loads((root/'各國資料整合.json').read_text(encoding='utf8')); raw=i['datasets']['原始檔整理']; assert 'japan_2002_2006_weekly' not in raw
raw['japan_2002_2006_weekly']={'format':obj['format'],'file':'WHO新生兒資料-26.json','country_code':'JPN','years':[2002,2006],'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'note':obj['note']}
(stage/'各國資料整合.json').write_text(json.dumps(i,ensure_ascii=False,separators=(',',':')),encoding='utf8')
p=stage/'causes.py'; s=p.read_text(encoding='utf8'); old="def japan_weekly_snapshot():\n    return read_cause_data()['japan']"; new="def japan_weekly_snapshot():\n    result = dict(read_cause_data()['japan'])\n    path = Path(__file__).resolve().parent / 'WHO新生兒資料-26.json'\n    if path.exists():\n        extra = json.loads(path.read_text(encoding='utf-8'))\n        if extra.get('format') != 'japan-neonatal-weekly-v1' or extra.get('country_code') != 'JPN':\n            raise ValueError('日本死亡登記分檔格式錯誤')\n        for year, record in extra['years'].items():\n            if year in result and result[year] != record:\n                raise ValueError('日本死亡登記年份重複且內容不同')\n            result[year] = record\n    return result"
assert old in s; p.write_text(s.replace(old,new),encoding='utf8')
doc=(root/'資料拆分說明.md').read_text(encoding='utf8'); doc+='\n`WHO新生兒資料-26.json` 為日本厚生勞動省 2002、2006 年的全國新生兒死因及四組日齡人數；該檔不是 WHO 資料。網站直接讀取此檔，未重複儲存於死亡原因資料檔。\n'; (stage/'資料拆分說明.md').write_text(doc,encoding='utf8')
