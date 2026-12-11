# 新生兒死亡率管理系統（SDG 3.2.2）

以 Python 標準函式庫啟動：`python server.py`，瀏覽 http://127.0.0.1:8000。系統提供死亡率趨勢、排名、資料表、死因與日齡，以及官方指標。

`data.json` 與 `who_snapshot.json` 為死亡率及來源快照；`死亡原因資料.json` 為死因資料；`官方指標資料.json` 為獨立的官方指標；`各國資料整合.json` 保存來源資料及索引。省級資料見 `static/provincial-causes.json`。來源與範圍見 `docs/`。

逐週資料依來源提供的年齡分組顯示，未提供交叉數據時不推算。更新死亡率可執行 `python who_refresh.py`。
