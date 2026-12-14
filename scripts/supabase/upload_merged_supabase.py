from pathlib import Path
import gzip
import hashlib
import json
from getpass import getpass
import psycopg

ROOT = Path(__file__).resolve().parents[2] / 'data' / 'archive'
FILES = ('WHO新生兒資料.json', 'WHO省分一級行政區新生兒資料.json')

def main():
    for name in FILES:
        if not (ROOT / name).is_file():
            raise SystemExit(f'找不到檔案：{name}')
    url = getpass('Supabase session pooler URL (hidden): ')
    with psycopg.connect(url, connect_timeout=15, gssencmode='disable', sslmode='require') as conn:
        for name in FILES:
            path = ROOT / name
            raw = path.read_bytes()
            data = json.loads(raw.decode('utf-8-sig'))
            if not isinstance(data, dict) or not isinstance(data.get('檔案'), dict) or data.get('資料檔數') != len(data['檔案']):
                raise ValueError(f'整合檔格式不正確：{name}')
            digest = hashlib.sha256(raw).hexdigest()
            packed = gzip.compress(raw)
            old = conn.execute('SELECT sha256 FROM neonatal_archive.files WHERE name = %s', (name,)).fetchone()
            if old and old[0] != digest:
                raise ValueError(f'資料庫已有同名不同內容，已停止以避免覆蓋：{name}')
            conn.execute('INSERT INTO neonatal_archive.files (name, content_gzip, sha256, runtime) VALUES (%s, %s, %s, false) ON CONFLICT (name) DO NOTHING', (name, packed, digest))
            result = conn.execute('SELECT content_gzip, sha256, runtime FROM neonatal_archive.files WHERE name = %s', (name,)).fetchone()
            if result is None or result[2] is not False or result[1] != digest or hashlib.sha256(gzip.decompress(bytes(result[0]))).hexdigest() != digest:
                raise ValueError(f'讀回驗證失敗：{name}')
            print(f'已驗證：{name}，原始 {len(raw)/1048576:.2f} MiB，壓縮後 {len(packed)/1048576:.2f} MiB', flush=True)
        size = conn.execute('SELECT pg_size_pretty(pg_database_size(current_database()))').fetchone()[0]
        print(f'資料庫大小（提交前）：{size}', flush=True)
    print('完成：兩個整合檔已上傳並驗證。原始分檔和網站設定未變更。', flush=True)

if __name__ == '__main__':
    main()
