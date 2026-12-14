from pathlib import Path
import gzip, hashlib, json, os, sys
from getpass import getpass

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))
from data_bootstrap import RUNTIME_NAMES, STATIC_FILES
from data_source_files import source_files

def main():
    import psycopg
    root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else PROJECT_ROOT
    url = os.environ.get('DATABASE_URL') or getpass('Supabase session pooler URL (hidden): ')
    found = set()
    with psycopg.connect(url, connect_timeout=15, gssencmode='disable', sslmode='require') as conn:
        conn.execute('CREATE SCHEMA IF NOT EXISTS neonatal_archive')
        conn.execute('REVOKE ALL ON SCHEMA neonatal_archive FROM PUBLIC, anon, authenticated')
        conn.execute('CREATE TABLE IF NOT EXISTS neonatal_archive.files (name text PRIMARY KEY, content_gzip bytea NOT NULL, sha256 text NOT NULL, runtime boolean NOT NULL)')
        conn.execute('REVOKE ALL ON neonatal_archive.files FROM PUBLIC, anon, authenticated')
        for name, raw in source_files(root):
            if name in found: raise ValueError('重複的來源檔案：'+name)
            found.add(name)
            json.loads(raw)
            runtime = name in RUNTIME_NAMES or name in {'static/' + n for n in STATIC_FILES}
            conn.execute('INSERT INTO neonatal_archive.files (name, content_gzip, sha256, runtime) VALUES (%s, %s, %s, %s) ON CONFLICT (name) DO UPDATE SET content_gzip=excluded.content_gzip, sha256=excluded.sha256, runtime=excluded.runtime', (name, gzip.compress(raw), hashlib.sha256(raw).hexdigest(), runtime))
            print('Uploaded:', name, flush=True)
        missing = (RUNTIME_NAMES | {'static/' + n for n in STATIC_FILES}) - found
        if missing: raise RuntimeError('Missing runtime files: '+', '.join(sorted(missing)))
    print('Done. Local originals were not modified.')

if __name__ == '__main__':
    main()
