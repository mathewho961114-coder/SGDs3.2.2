"""Aggregate 2024 national NCHS public-use mortality records by age and cause.
Requires the extracted CDC files (or ZIP archives) and pdfplumber to rebuild the snapshot.
No identifying fields are read or linked. National resident records only.
"""
import collections, json, re, zipfile, subprocess, shutil
from contextlib import ExitStack
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
import sys
sys.path.insert(0, str(ROOT))
from cause_store import read_cause_data, update_cause_data
ZIP_URL='https://ftp.cdc.gov/pub/Health_Statistics/NCHS/Datasets/DVS/mortality/mort2024us.zip'
GUIDE_URL='https://ftp.cdc.gov/pub/Health_Statistics/NCHS/Dataset_Documentation/DVS/mortality/2024-Mortality-Public-Use-File-Documentation.pdf'
ZH={'089':'極低出生體重或極度早產','090':'其他低出生體重或早產','117':'其他周產期病況','076':'胎膜早期破裂影響新生兒','106':'新生兒細菌性敗血症','123':'心臟先天畸形','096':'新生兒呼吸窘迫','127':'泌尿生殖系統先天畸形','080':'胎盤併發症影響新生兒','128':'肌肉骨骼、肢體及皮膚先天畸形','132':'其他先天畸形及變形','110':'新生兒出血','130':'愛德華氏症','075':'子宮頸機能不全影響新生兒','115':'新生兒壞死性腸炎','119':'無腦症及類似畸形','103':'肺不張','094':'子宮內缺氧','136':'其他症狀、徵象及臨床檢驗異常','082':'絨毛膜羊膜炎影響新生兒','135':'嬰兒猝死症候群'}
ZH.update({'026':'白血病','058':'急性支氣管炎及急性細支氣管炎','091':'妊娠期過長及高出生體重相關障礙','111':'新生兒出血病','148':'意外吸入或吞入食物及其他異物導致呼吸道阻塞','149':'意外暴露於煙、火或火焰',

'002':'特定腸道感染病','003':'感染性腹瀉及腸胃炎','007':'百日咳','008':'腦膜炎雙球菌感染','010':'先天性梅毒',
'018':'其他及未明示病毒病','022':'其他及未明示感染與寄生蟲病','027':'其他及未明示惡性腫瘤','028':'原位腫瘤、良性腫瘤及性質未定或未知的腫瘤',
'030':'貧血','031':'出血性病況及其他血液與造血器官疾病','032':'特定免疫機制障礙','035':'營養缺乏','036':'囊性纖維化',
'037':'體液減少、液體電解質及酸鹼平衡障礙','038':'其他內分泌、營養及代謝疾病','040':'腦膜炎','043':'其他未分類缺氧性腦損傷',
'044':'其他神經系統疾病','047':'肺心症及肺循環疾病','048':'心包膜炎、心內膜炎及心肌炎','049':'心肌病','050':'心臟停止','051':'腦血管疾病',
'052':'其他循環系統疾病','062':'其他及未明示呼吸系統疾病','064':'胃炎、十二指腸炎與非感染性腸炎及結腸炎','065':'腹腔疝氣及無疝氣腸阻塞',
'066':'其他及未明示消化系統疾病','068':'腎衰竭及其他腎臟障礙','069':'其他及未明示泌尿生殖系統疾病','072':'母體高血壓疾病影響新生兒',
'073':'其他可能與本次妊娠無關的母體狀況影響新生兒','077':'多胞胎妊娠影響新生兒','078':'其他母體妊娠併發症影響新生兒',
'081':'臍帶併發症影響新生兒','083':'其他及未明示胎膜異常影響新生兒','084':'其他待產及分娩併發症影響新生兒',
'085':'經胎盤或母乳傳遞有害物質影響新生兒','087':'胎兒生長遲緩及營養不良','092':'產傷','095':'出生窒息','098':'先天性肺炎','099':'新生兒吸入症候群',
'100':'周產期間質性肺氣腫及相關病況','101':'周產期肺出血','102':'周產期慢性呼吸疾病','104':'其他周產期呼吸病況',
'107':'新生兒臍炎伴有或不伴輕微出血','108':'其他周產期特有感染','112':'同種免疫引起的新生兒溶血病及其他周產期黃疸',
'113':'血液疾病','114':'糖尿病母親嬰兒症候群及新生兒糖尿病','116':'非溶血病引起的胎兒水腫','120':'先天性腦積水','121':'脊柱裂',
'122':'其他神經系統先天畸形','124':'其他循環系統先天畸形','125':'呼吸系統先天畸形','126':'消化系統先天畸形','129':'唐氏症',
'131':'巴陶氏症','133':'其他未分類染色體異常','137':'其他疾病','141':'機動車事故','143':'跌倒或墜落','145':'意外溺水',
'146':'床上意外窒息及絞勒','147':'其他意外窒息及絞勒','150':'意外中毒及接觸有害物質','151':'其他及未明示意外事故',
'153':'以懸吊、絞勒或窒息方式他殺','155':'疏忽、遺棄及其他虐待症候群','156':'其他及未明示方式他殺','157':'醫療及手術照護併發症','158':'其他外因'
})

AGE_LABELS=('0–6 天','7–13 天','14–20 天','21–27 天')
YEARS={2023:([10202,1425,834,620],98,'https://www.cdc.gov/nchs/data/nvsr/nvsr74/nvsr74-10.pdf'),
       2024:([10395,1487,763,601],97,'https://www.cdc.gov/nchs/data/nvsr/nvsr75/nvsr75-07.pdf')}
payload=dict(read_cause_data()['usa'])
for year,(expected,expected_rows,report) in YEARS.items():
    guide=('https://ftp.cdc.gov/pub/Health_Statistics/NCHS/Dataset_Documentation/DVS/mortality/Multiple-Cause-Record-Layout-2021.pdf' if year == 2021 else f'https://ftp.cdc.gov/pub/Health_Statistics/NCHS/Dataset_Documentation/DVS/mortality/{year}-Mortality-Public-Use-File-Documentation.pdf')
    source=f'https://ftp.cdc.gov/pub/Health_Statistics/NCHS/Datasets/DVS/mortality/mort{year}us.zip'
    labels=json.loads((ROOT / 'data' / 'archive' / '各國資料整合.json').read_text(encoding='utf-8'))['datasets']['原始檔整理']['pdf_documents']['cdc_infant_cause_labels'][str(year)]
    assert len(labels)==158
    counts=collections.defaultdict(lambda:[0,0,0,0]); totals=[0]*4
    path=ROOT/f'us_mortality_{year}.zip'
    with ExitStack() as stack:
        extracted=list((ROOT/'原始資料').glob(f'VS{str(year)[-2:]}MORT.DUSMCPUB*'))
        if len(extracted)==1:
            proc=None; records=stack.enter_context(extracted[0].open('rb'))
        elif len(extracted)>1:
            raise RuntimeError(f'發現多個 {year} 年解壓檔，無法確定來源')
        else:
            z=stack.enter_context(zipfile.ZipFile(path)); assert len(z.infolist())==1
            info=z.infolist()[0]
            if info.compress_type==9:
                executable=ROOT/'.tools_7za'/'7za.exe'
                if not executable.exists():
                    executable=shutil.which('7za') or shutil.which('7z')
                if not executable: raise RuntimeError('重建 Deflate64 資料需要 7-Zip 命令列工具')
                proc=stack.enter_context(subprocess.Popen([str(executable),'e','-so',str(path)],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL))
                records=proc.stdout
            else:
                proc=None; records=stack.enter_context(z.open(info))
        for line in records:
            age=line[80:82]
            if age in (b'01',b'02',b'03',b'04',b'05',b'06',b'07',b'08'): group=0
            elif age in (b'09',b'10',b'11'): group=int(age)-8
            else: continue
            if line[19:20]==b'4': continue
            assert line[19:20] in (b'1',b'2',b'3') and line[101:105]==str(year).encode()
            code=line[156:159].decode('ascii')
            assert code in labels and not re.match(r'^1\s',labels[code]), code
            counts[code][group]+=1; totals[group]+=1
        if proc is not None: assert proc.wait()==0, '7-Zip 解壓錯誤'
    assert totals==expected
    rows=[]
    for code,weeks in sorted(counts.items()):
        original=labels[code]; name=ZH.get(code,original)
        rows.append({'code':'US130-'+code,'cause':name,'original_cause':original,'weekly_values':weeks,'value':sum(weeks),'age':'；'.join(f'{a}：{n}' for a,n in zip(AGE_LABELS,weeks)),'low':None,'high':None})
    assert len(rows)==expected_rows and [sum(r['weekly_values'][i] for r in rows) for i in range(4)]==totals
    untranslated=any(r['cause']==r['original_cause'] for r in rows)
    note=f'美國 CDC {year} 年死亡登記公開資料；美國居民、男女合計，依根本死因之嬰兒 130 分類中互斥的已記錄類別統計，未加權；不是出生死亡連結檔。'
    if untranslated: note+='部分分類保留官方英文原名。'
    age_note='按 CDC 嬰兒日齡分類：0–6、7–13、14–20、21–27 天；來源將週數未明者納入 7–13 天，不能視作精確日齡皆已知。為美國全國資料，無州別。'
    payload[str(year)]={'source_kind':'USA_MORT_WEEKLY','source':source,'weekly_totals':totals,'rows':rows,'source_note':note,'age_note':age_note,'age_rows':[{'cause':a,'value':n} for a,n in zip(AGE_LABELS,totals)],'source_links':[{'title':f'CDC {year} 死亡登記資料與使用說明','url':'https://www.cdc.gov/nchs/nvss/mortality_public_use_data.htm'},{'title':f'CDC {year} 死亡登記檔案字典','url':guide},{'title':f'CDC {year} 新生兒死亡總數核對','url':report}]}
update_cause_data('usa', payload)
