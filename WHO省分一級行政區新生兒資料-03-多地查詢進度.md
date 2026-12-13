# 省級新生兒死亡資料：查詢進度與待核事項

> 更新：下文美國查詢失敗是早期紀錄，之後已取得部分資料，請以本段與各檔的限制說明為準。`010`、`011`、`014` 分別是 2017–2024 年四週齡的 ICD-10 章、子章及較細死因部分結果，分類層級互相重疊，不可加總；`015` 和 `017` 為 2007–2016 及 2003–2006 年第一週部分資料。缺列不等於零，未公開的 0–9 人不可推算。`012` 港澳資料標為待核對，`013` 僅是香港全因逐週總數。`016` 是中國大陸來源與規格說明，並非實際資料。全部指定國家／地區及四週齡交叉資料仍未完成。此檔名前綴不表示資料由 WHO 發布。

查詢日期：2026-12-13。需求為澳洲、奧地利、比利時、加拿大、丹麥、法國、德國、希臘、義大利、北韓、南韓、中國大陸、台灣、香港、澳門、英國及美國，各年一級行政區、死因與四週齡交叉死亡人數。本紀錄為研究進度，並非已完成的資料集。日本現有 01 檔不計入此次指定清單。

## 組別與資料規則

採出生至未滿 7 日、7 至未滿 14 日、14 至未滿 21 日、21 至未滿 28 日。遇未明確提供之值、保密遮罩、或未公開資料，不填零、不按比例拆分。行政區與人口範圍依來源標明；國家全國估計不能充當省份實測值。檔名沿用系統前綴，並不代表數據由世界衛生組織發布。

## 美國：CDC WONDER 潛在來源

CDC 2017–2024 擴充版具母親居住州、死亡年、ICD-10 死因和出生後日齡分類；22 類死亡日齡包括 7–13、14–20、21–27 日與第一週較細分組。資料庫以保密規則遮罩小數字，不能用其他查詢反推。7–13 日分類包含來源標註的週數不詳紀錄，使用時應註明。https://wonder.cdc.gov/wonder/help/lbd-expanded.html

使用者已同意資料使用條款；2026-12-13 嘗試透過瀏覽器查詢州×年份×ICD 子章×0–6 日，結果出現網站「An error occurred while processing your request」，尚未取得可核實輸出。不可將此紀錄視為已取得數據。可待來源恢復後縮小查詢範圍重試，並依 CDC 資料使用限制保留遮罩。https://wonder.cdc.gov/lbd-current-expanded.html

奧克拉荷馬州 1957 年衛生統計報告表 14 似有四週齡與死因交叉，線上辨識文本的死因列合計與總計不相符；原始掃描頁尚未成功取得核對，暫不轉錄。1959 年表 15 的辨識亦存在欄位與標題疑點。https://oklahoma.gov/content/dam/ok/en/health/health2/aem-documents/data-and-statistics/vital-statistics/1957%20HealthStats%20part%20II.pdf#page=13

## 加拿大

加拿大統計局表 13-10-0712-01 有全國逐週齡，不具省級；表 13-10-0713-01 有省份但其公開年齡組含 7–27 日合計，未見可分後三週與死因交叉。1990 年官方歷史表按省有 0–6、7–13、14–27 日全因數，無死因交叉且 14–27 日無法拆開。https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=1310071301 https://publications.gc.ca/collections/collection_2018/statcan/84-211/CS84-211-1990.pdf#page=31

## 奧洲、奧地利、德國與中國大陸

澳洲 AIHW 國家圍產期死亡資料庫包含各州及新生兒死亡時間、死因等資料，公開儀表板是否支援完整交叉，仍待實際核對。https://www.aihw.gov.au/about-our-data/our-data-collections/national-perinatal-mortality-data-collection-npmdc

奧地利統計局有各邦嬰兒死亡、生命時長表及 STATcube；目前尚未確認其提供四週×死因×邦交叉表。https://www.statistik.at/en/statistics/population-and-society/population/deaths/infant-mortality

德國聯邦統計局分別列嬰兒存活日齡及邦級統計；已核查網頁與歷史死因表尚不足證明具所需完整交叉。https://www.destatis.de/DE/Themen/Gesellschaft-Umwelt/Bevoelkerung/Sterbefaelle-Lebenserwartung/Tabellen/_tabellen.html

中國大陸資料查證詳見同資料夾「WHO省分一級行政區新生兒資料-02-中國大陸查詢紀錄.md」。研究中所稱次國家分區為東中西區域及城鄉，不能當成省級資料。https://pmc.ncbi.nlm.nih.gov/articles/PMC5250590/

## 尚待完成

其餘國家及地區的官方來源、所有可用年份、行政區定義、原始數值、許可／保密與來源一致性仍須逐一核查；英國和美國已有系統資料必須先盤點其年齡與地區粒度。尚無足以宣稱完成全部指定資料的證據。
