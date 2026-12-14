from pathlib import Path
from getpass import getpass
import gzip,hashlib
import psycopg

name = '省分資料查詢紀錄.md'
path = Path(__file__).resolve().parents[2] / 'docs' / 'records' / name
if not path.is_file(): raise SystemExit('找不到整合後的文件：' + name)
raw = path.read_bytes()
digest = hashlib.sha256(raw).hexdigest()
url = getpass('Supabase session pooler URL (hidden): ')
with psycopg.connect(url, connect_timeout=15, gssencmode='disable', sslmode='require') as conn:
    old = conn.execute('SELECT sha256 FROM neonatal_archive.files WHERE name=%s', (name,)).fetchone()
    if old and old[0] != digest: raise SystemExit('資料庫已有同名不同內容，已停止避免覆蓋。')
    conn.execute('INSERT INTO neonatal_archive.files (name,content_gzip,sha256,runtime) VALUES (%s,%s,%s,false) ON CONFLICT (name) DO NOTHING', (name,gzip.compress(raw),digest))
    item=conn.execute('SELECT content_gzip,sha256,runtime FROM neonatal_archive.files WHERE name=%s',(name,)).fetchone()
    if not item or item[2] is not False or item[1] != digest or hashlib.sha256(gzip.decompress(bytes(item[0]))).hexdigest()!=digest:
        raise SystemExit('資料讀回驗證失敗，交易已取消。')
print('完成：省分資料查詢紀錄已上傳並校驗。')
