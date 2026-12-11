# 新生兒死因與死亡日齡：資料來源調查

## 五地補充查核（2026-12-10）

- 台灣：國民健康署委託的[兒童死亡原因回溯分析工作手冊表一](https://www.cdr.org.tw/upload/%E5%8F%83%E8%80%83%E6%96%87%E7%8D%BB/%E5%8F%83%E8%80%83%E6%96%87%E7%8D%BB/0.%E7%B0%A1%E5%A0%B1/%E7%B8%A3%E5%B8%82%E6%8E%A8%E5%8B%95%E5%85%92%E7%AB%A5%E6%AD%BB%E4%BA%A1%E5%8E%9F%E5%9B%A0%E5%9B%9E%E6%BA%AF%E5%88%86%E6%9E%90%E5%B7%A5%E4%BD%9C%E6%89%8B%E5%86%8A_%E3%80%90112%E5%B9%B43%E6%9C%88%E5%AE%9A%E7%89%88%E3%80%91.pdf#page=13) 全國 2020 年 0–6 天 307 人、7–27 天 80 人；2021 年 0–6 天 332 人、7–27 天 93 人，按死亡地統計，無死因交叉。2021 年原表自動擷取的戶籍地細目與其 93 人合計有差異，需以原表圖像核對；另見同文圖三確認 2021 年早期 332 人。這些分組不能算逐日平均及最小、最大日齡。
- 澳門：[2023 人口統計](https://www.dsec.gov.mo/getAttachment/53dad4bb-ad37-431d-b83b-ca8ad92bc345/C_DEM_PUB_2023_Y.aspx#page=7) 表列 2023 年未滿 28 日 7 人、其中未滿 7 日 5 人；2022 年依序為 4 人和 2 人。相減得到 7–27 日人數分別為 2 人、2 人。這些是全死因，表中的十大死因則是全部年齡，不能當新生兒死因。2021 年未滿 28 日 7 人、未滿 7 日 6 人，見[2022 人口統計](https://www.dsec.gov.mo/getAttachment/84d853ed-5707-498c-a7e4-176b3bb7df4a/C_DEM_PUB_2022_Y.aspx#page=7)。
- 加拿大：[Statistics Canada 表 13-10-0713-01](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=1310071301&request_locale=en) 的搜尋索引顯示 2020–2024 年早期日齡分組，但 2026-12-10 直接開啟表格時顯示資料暫無；API 查詢表格不可用、CSV 404，故不以搜尋索引代替現行資料。表是全死因，非死因與日齡交叉。
- 北韓與中國大陸：WHO [2023 GHE 國別死因彙總](https://www.who.int/data/gho/data/themes/mortality-and-global-health-estimates/ghe-leading-causes-of-death) 的所下載檔案已實際核對工作表，最細小兒年齡為 0–4 歲；不可當成 0–27 天。北韓 [UNICEF 健康頁](https://www.unicef.org/dprk/health) 有早產、感染等一般敘述，但無按年死因數值，不能繪製圓餅圖。

調查日期：2026-12-10。目標為依國家／地區及死亡年份，取得活產後 0–27 天死亡的互斥死因、人數，以及每一死因的死亡日齡平均、最小與最大值。此筆記只記錄來源和已確認的欄位，未證實可直接下載並使用所有國家／年份的紀錄。

## 2026-12-10 WHO 原始檔實際驗證

下載 [WHO Mortality Database 官方檔案](https://www.who.int/data/data-collection-tools/who-mortality-database/) 中截至 2026-02-23 的 ICD-10 2021 年起檔、國家代碼與 2026 文件；檔案使用受 WHO 說明限制：資料僅以非商業目的提供，提供第三方資料應依 WHO 頁面指引。

文件明載 `List=104` 是 ICD-10 四字符詳細編碼，`IM_Frmat=01` 時 `IM_Deaths1`、`IM_Deaths2`、`IM_Deaths3` 分別為 0、1–6、7–27 天。`IM_Frmat=02` 的第 1 欄是 0–6 天，第 3 欄為 7–27 天；`08` 僅 0–365 天不可推算 0–27 天。空 `Admin1` 和 `SubDiv` 指全國資料，性別 1/2/9 分別男、女、未知。

實檔中以下資料均為 `104/01`、全國，逐國逐年篩選非彙總 ICD 代碼（正則 `[A-Z][0-9][0-9][0-9A-Z]?`），合計性別 1、2、9 與前三日齡欄。每一國年所有 ICD 明細的總和均與該國年 `AAA` 總計相符：

| 地區 | WHO 國碼 | 已核對年份 |
| --- | --- | --- |
| 澳洲 | 5020 | 2021–2024 |
| 奧地利 | 4010 | 2021–2024 |
| 比利時 | 4020 | 2021–2022 |
| 丹麥 | 4050 | 2021–2022 |
| 法國 | 4080 | 2021–2023 |
| 希臘 | 4140 | 2021–2022 |
| 義大利 | 4180 | 2021–2023 |
| 日本 | 3160 | 2021–2023 |
| 南韓 | 3325 | 2021–2023 |
| 香港 | 3090 | 2021–2024 |
| 英國 | 4308 | 2021–2024 |

英國各分區另列，不能再加進英國全境。香港和希臘有未知性別欄，不能只選男、女。澳洲 2023 年 660 名與 [澳洲統計局](https://www.abs.gov.au/statistics/health/causes-death/perinatal-deaths/latest-release)公布數一致；英國 2023 年為 2,013 名。資料為登記人數而非 WHO 全球健康估計。加總檢查不取代逐筆死因分類和來源覆蓋查證。

加拿大 2021–2024 的格式為 08，無法分離新生兒。德國、中國大陸、北韓、台灣與澳門在上述檔案未找到可驗證的相應記錄，不代表其他官方來源無資料。`hlth_cd_infoeu` 只有 EU27/EU28 整體有死因與日齡交叉；[Eurostat `hlth_cd_info`](https://ec.europa.eu/eurostat/databrowser/view/HLTH_CD_INFO/default/table?lang=en) 是各國未滿一歲死因率，不能冒充國家新生兒死因。

另對 WHO 2013–2016 和 2017–2020 壓縮檔依相同國別、性別、ICD 詳細編碼及 `AAA` 總計做交叉核對，可用範圍如下：澳洲、奧地利、比利時、法國、義大利、日本、南韓、香港均為 2013–2020；丹麥為 2016–2020（2013–2015 是 `IM_Frmat=08`）；希臘為 2014–2020；德國為 2013–2015、2017–2020；英國為 2013–2016、2018–2020。加拿大 2013–2020 均為 `08`。

香港 2013–2020、希臘 2020、德國 2017 存在性別 9，計算時須保留。德國 2016 有性別 9 的死因明細 2 人，但無對應性別 9 的 `AAA` 總計，明細合計 1,920，`AAA` 合計 1,918，需另行核實；英國 2017 有 36 筆死亡年齡欄空白，只計完整欄位的 ICD 明細合計 2,115，低於 `AAA` 的 2,120，不得把缺漏當零。這兩個國年未列入可核對範圍。

## 跨國來源

- [WHO Mortality Database](https://www.who.int/data/data-collection-tools/who-mortality-database/) 提供各地通報的死因登記原始彙總檔（ICD-10 可下載 CSV 壓縮檔），包括國家、年份、性別、死因及年齡；[WHO 說明](https://platform.who.int/mortality/about/about-the-who-mortality-database) 指出涵蓋 120 多個國家和地區，但不能據此假設本需求的所有地區、年份、細分日齡或死因都有資料。各欄位的年齡分組、國別及年份覆蓋、授權與異常值須逐一解析官方文件與實檔。
- [WHO 全球健康估計](https://www.who.int/data/global-health-estimates) 有國家、年齡、性別和死因的模型估計；估計值不能標成死亡登記實數。先前測試 GHO `MORT_100` 國家與年份的新生兒查詢未取得紀錄，因此不能把此 API 稱為已驗證可用的資料來源。
- [Eurostat 死因統計方法](https://ec.europa.eu/eurostat/statistics-explained/index.php?title=Causes_of_death_statistics_-_methodology) 及 [2024 手冊](https://ec.europa.eu/eurostat/documents/3859598/20148934/KS-GQ-24-016-EN-N.pdf/d93d504c-c7c7-baa7-bd87-19f80f2d573d) 說明早期新生兒按 0–6 日與死因收集；[嬰兒死亡資料表](https://ec.europa.eu/eurostat/databrowser/view/hlth_cd_infoeu/default/table?lang=en) 可作來源候選，必須驗證資料表是否支援個別國家、年份、計數與所需年齡交叉，而非假設皆有。晚期年齡分組並不提供每個日齡；[Eurostat 中繼資料](https://ec.europa.eu/eurostat/cache/metadata/EN/hlth_cdeath_sims.htm) 說明某些小數量資料會保密抑制。

## 逐地候選來源與查證狀態

| 國家／地區 | 候選來源與已查證內容 | 本次限制 |
| --- | --- | --- |
| 澳洲 AUS | [AIHW 新生兒及死產資料庫](https://www.aihw.gov.au/about-our-data/our-data-collections/national-perinatal-mortality-data-collection-npmdc) 收集時間和死因；[報告](https://www.aihw.gov.au/reports/mothers-babies/australias-mothers-babies/contents/stillbirths-neonatal-deaths/stillbirths-and-neonatal-deaths-in-australia) 區分新生兒死因分類。 | 報告有圍產期／死產混合口徑；未查證可公開取得逐案死亡日齡及死因的交叉資料。 |
| 奧地利 AUT | 上述 Eurostat、WHO Mortality Database 為官方候選。 | 未驗證奧地利逐年死因與日齡交叉數據。 |
| 比利時 BEL | 上述 Eurostat、WHO Mortality Database 為官方候選。 | 未驗證比利時逐年死因與日齡交叉數據。 |
| 丹麥 DNK | 上述 Eurostat、WHO Mortality Database 為官方候選。 | 未驗證丹麥逐年死因與日齡交叉數據。 |
| 法國 FRA | 上述 Eurostat、WHO Mortality Database 為官方候選。 | 未驗證法國逐年死因與日齡交叉數據。 |
| 德國 DEU | 上述 Eurostat、WHO Mortality Database 為官方候選。 | 未驗證德國逐年死因與日齡交叉數據。 |
| 希臘 GRC | 上述 Eurostat、WHO Mortality Database 為官方候選。 | 未驗證希臘逐年死因與日齡交叉數據。 |
| 義大利 ITA | 上述 Eurostat、WHO Mortality Database 為官方候選。 | 未驗證義大利逐年死因與日齡交叉數據。 |
| 加拿大 CAN | [加拿大統計局嬰兒死亡人數及死亡率](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=1310071201) 提供死亡時年齡資料。 | 該表是否可同時按死因與日齡交叉及逐年統計未確認。 |
| 日本 JPN | [厚生勞動省人口動態統計](https://www.mhlw.go.jp/toukei/saikin/hw/jinkou/suii01/) 列有死因統計；[統計說明](https://www.mhlw.go.jp/toukei/saikin/hw/jinkou/kakutei06/gaiyou.html) 定義新生兒死亡。 | 未確認公開年齡與死因的逐日交叉表及機器可讀介面。 |
| 北韓 PRK | [UNICEF 北韓健康資料](https://www.unicef.org/dprk/health) 描述早產、感染與低體溫等主要原因；WHO 全球估計可作可能來源。 | 該頁為概述，沒有逐年死因人數及日齡交叉數據；不能用文字敘述編造圓餅圖。 |
| 南韓 KOR | [韓國統計廳死因統計](https://www.kostat.go.kr/boardDownload.es?bid=218&list_no=427216&seq=6) 有嬰兒主要死因。 | 嬰兒為未滿一歲，不可當成 0–27 天；日齡交叉資料未確認。 |
| 中國大陸 CHN | [國家統計局婦幼健康調查制度](https://www.stats.gov.cn/fw/bmdcxmsp/bmzd/202506/t20250605_1960056.html) 描述死亡監測及統計發布。 | 個案日齡與死因是否以公開資料/API 取得未確認。 |
| 台灣地區 TWN | [衛福部死因統計檔資料庫手冊](https://www.mohw.gov.tw/dl-95546-959bc000-693a-4d96-903d-d88d1e9ad1ad.html) 明列 `ICD10` 死因與 `NB_DAGE` 新生兒 00–27 日齡，理論上可計算各死因的日齡平均及最小／最大。 | 手冊證明欄位存在，不證明逐筆資料可公開下載；資料使用資格、申請、隱私與小數量抑制須向衛福部確認。 |
| 香港 HKG | [政府統計處嬰兒死亡趨勢報告](https://www.censtatd.gov.hk/en/data/stat_report/product/FA100108/att/B72305FC2023XXXXB0100.pdf) 含嬰兒死因統計。 | 未證實逐年新生兒日齡及死因交叉資料公開取得。 |
| 澳門 MAC | [統計暨普查局人口統計](https://www.dsec.gov.mo/getAttachment/84d853ed-5707-498c-a7e4-176b3bb7df4a/C_DEM_PUB_2022_Y.aspx) 說明死亡登記與根本死因。 | 未證實逐年新生兒日齡及死因交叉資料公開取得。 |
| 英國 GBR | [英格蘭及威爾斯嬰兒死亡資料集](https://www.ons.gov.uk/peoplepopulationandcommunity/birthsdeathsandmarriages/deaths/datasets/childmortalitystatisticschildhoodinfantandperinatalchildhoodinfantandperinatalmortalityinenglandandwales/2017) 提供死因分組。 | 僅涵蓋英格蘭與威爾斯，不可直接代表英國全境；需另查蘇格蘭與北愛爾蘭及精確日齡。 |
| 美國 USA | [CDC WONDER 連結出生／嬰兒死亡資料](https://wonder.cdc.gov/wonder/help/lbd-expanded.html) 可以查死因與死亡年齡組；0–6 天有較細分組，7–27 天仍分段，且 0–9 宗會保密抑制。 | 分組及抑制使精確每死因平均／極值不可得；需再確認查詢介面自動化方式與使用條款。 |

## 統計與呈現限制

1. 圓餅圖的區塊需採互斥死因分類，分母只能使用來源涵蓋的死亡事件；不可混合 ICD 上下層分類、根本死因及多重死因，也不可把估計數與登記數相加。
2. 年齡分組只能算區間界限或在標明方法時估算平均；不能把組距中點或 0、27 的新生兒定義冒充實際平均或實際觀測極值。存在抑制與缺漏時須另外說明。
3. 「被打」可對應經官方登記判定的外因／傷害 ICD 類別，但不能由感染、傷害的一般分類推定事件或行為；病毒感染亦須對應來源的實際編碼與可用性。
4. 後續開發宜先選出可讀取、口徑明確且有代表性數值的來源，逐年比對來源表及權限，再按國別接入；不可因資料缺失或 API 空回傳而顯示零。
