# 新生兒死亡率管理系統（SDG 3.2.2）

以 Python 啟動：`python server.py`，再開啟 http://127.0.0.1:8000。Render 仍使用根目錄的 `render.yaml`、`server.py` 和 `requirements.txt`。

## 資料夾結構

- `static/`：網站介面、圖片及前端資料。
- `data/archive/`：整合後的 WHO 國家與省分資料、原始分檔 ZIP 備份及研究資料。
- `docs/`：資料研究、來源說明；`docs/records/` 保存整理說明和省分查詢紀錄。
- `scripts/supabase/`：Supabase 的匯入、上傳與核對工具。
- `scripts/research/`：資料查核及拆分檔閱讀工具。
- `scripts/maintenance/`：歷史維護、介面及測試輔助程式；請先確認用途再執行。
- `tests/`：自動化測試。

網站執行時直接使用的 `data.json`、`who_snapshot.json`、`死亡原因資料.json`、`官方指標資料.json`，以及後端 Python 模組保留在根目錄，確保現有網站和部署方式能正常使用。

## 常用指令

從專案根目錄執行：

```powershell
py -3 server.py
py -3 scripts/supabase/upload_merged_supabase.py
py -3 scripts/supabase/upload_province_notes.py
py -3 scripts/supabase/verify_supabase_data.py
py -3 who_refresh.py
```

連線 Supabase 時請勿分享資料庫密碼或完整連線網址。`who_refresh.py` 更新 WHO 新生兒死亡率，並不會自動更新 Supabase 的死亡原因資料。WHO 原始來源和使用限制請見 `docs/records/DATA_SOURCES.md` 及 `docs/`。
