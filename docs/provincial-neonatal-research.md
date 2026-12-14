# 省級新生兒死因與日齡資料查核

查核日期：2026-12-11。目標為同時核實地區、統計年、出生後日齡、死因與人數；下面的資料不能跨不同表格拼接為日齡與死因的交叉人數。

## 日本

- [厚生勞動省人口動態調查表 12-22](https://www.e-stat.go.jp/stat-search/files?cycle=1&layout=dataset&month=24101212&tclass1=000001053058&tclass2=000001053060&toukei=00450011&tstat=000001028897&year=20240) 提供都道府縣、死因、性別及新生兒（未滿 4 週）死亡數；表 12-20 則提供都道府縣、日齡、性別，但不含死因。兩表不構成日齡與死因交叉資料。上表 2024 年為月報概數，使用時不可標為確定數。[e-Stat 確定數表](https://www.e-stat.go.jp/stat-search/database?data=1&layout=dataset&metadata=1&query=%E8%82%BA%E7%82%8E&statdisp_id=0003412080) 涵蓋都道府縣、新生兒死因及死亡月；死亡月並非出生後日齡。
- [滋賀縣令和 5 年健康福祉統計年報表 22](https://www.pref.shiga.lg.jp/file/attachment/5574781.pdf#page=33)，引用厚勞省人口動態統計：2023 年新生兒死亡 10 人，周產期發生之病態 6 人、先天畸形及染色體異常 4 人；該頁另列出生後未滿 1 週死亡 7 人、1 週以上未滿 4 週死亡 3 人。後兩項為各死因合計，無死因交叉數據。
- [厚勞省 ICD 指引](https://www.mhlw.go.jp/content/10700000/001637950.pdf#page=239) 建議 7–13、14–20、21–27 天的呈現方式，但這只是統計方法建議，不能據此斷言公開的都道府縣死因交叉資料存在。

## 澳洲

- [ABS 2025 年周產期資料表](https://www.abs.gov.au/statistics/health/causes-death/perinatal-deaths/2025) 表 3 有各州及領地 2021–2025 年新生兒死亡總數，按登記年及母親慣常居住地，為保密小數值有隨機調整；沒有州別各日齡及死因交叉。
- [昆士蘭 QFCC 2023–24 年報表 2.1](https://www.qfcc.qld.gov.au/sites/default/files/2025-02/QFCC%20Annual%20Report%20Deaths%20of%20children%20and%20young%20people%20QLD%202023-24.pdf#page=27) 提供五個財政年度合計、僅自然死因；出生後 0–6 天周產期病態 556 人，先天異常 194 人，其他自然病態 8 人。7–27 天無法再拆週。該表排除意外、未明及待確認死因，不能當成全死因總量或單一年份。

- [AIHW National Perinatal Mortality Data Collection](https://www.aihw.gov.au/about-our-data/our-data-collections/national-perinatal-mortality-data-collection-npmdc) 由各州及領地提供資料，涵蓋死因及時間；客製表可能須資料提供者批准，個案資料另有倫理或資料持有人審查限制。
- [AIHW 2021 年報告](https://www.aihw.gov.au/reports/mothers-babies/australias-mothers-babies/contents/stillbirths-neonatal-deaths/stillbirths-and-neonatal-deaths-in-australia) 將時間敘述為出生後 1–7 天及 8–28 天，與本系統 0–6、7–13、14–20、21–27 天邊界不同；州別比率、全澳死因及時間摘要不可拼成州別每週死因人數。其死因使用 PSANZ 分類，與 ICD 根本死因比較須保留定義。

## 加拿大

- 加拿大統計局 [13-10-0713-01](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=1310071301) 按居住省／領地提供未滿 1 天、1–6 天及 7–27 天的新生兒死亡總數，但該表不提供死因交叉；7–27 天亦不能拆分為三週。資料有部分保密或覆蓋註記，使用時必須保留。

## 中國大陸

- [陝西省監測研究](https://www.frontiersin.org/journals/public-health/articles/10.3389/fpubh.2026.1801740/full) 在 2014–2023 十年合計中記載 0–6 天出生窒息 140 人。研究覆蓋 6 市 9 區縣共 141 個監測點，約占全省活產的 9%，不可當成全省完整登記人數或任一年度數據；僅此一類不能證明該組所有死因的排名。
- [中國 2014–2018 新生兒研究](https://bmjopen.bmj.com/content/11/2/e042654) 主要按全國及城鄉、0–6 天與 7–27 天報告，並非各省每週死亡人數。[中國省級 GBD 研究](https://pmc.ncbi.nlm.nih.gov/articles/PMC6891889/) 的日齡分組亦為 0–6 天及 7–27 天，不提供所需後三週。

## 英格蘭及威爾斯

- [英國國家統計局死因方法說明](https://www.ons.gov.uk/peoplepopulationandcommunity/birthsdeathsandmarriages/deaths/methodologies/userguidetochildmortalitystatistics) 指出其新生兒死亡證明書的嬰兒及母體主要病況採相同權重，因此無法如一般死亡資料般指定單一根本死因。任何匯入須保留分類口徑，不得直接與 ICD 單一根本死因混同。
