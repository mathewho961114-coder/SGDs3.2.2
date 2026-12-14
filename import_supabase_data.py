import gzip, hashlib, json, os, sys
from pathlib import Path
from getpass import getpass
from data_bootstrap import PREFIXES, STATIC_FILES, RUNTIME_NAMES

def main():
    import psycopg
    root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent
    url = os.environ.get('DATABASE_URL') or getpass('Supabase session pooler URL (hidden): ')
    paths = [p for p in root.iterdir() if p.is_file() and p.suffix == '.json' and (p.name == '死亡原因資料.json' or p.name.startswith(PREFIXES))]
    paths += [root / 'static' / name for name in STATIC_FILES]
    names = {str(p.relative_to(root)).replace('\\', '/') for p in paths if p.exists()}
    missing = (RUNTIME_NAMES | {'static/' + n for n in STATIC_FILES}) - names
    if missing:
        raise SystemExit('Missing runtime files: ' + ', '.join(sorted(missing)))
    with psycopg.connect(url, connect_timeout=15, gssencmode='disable', sslmode='require') as conn:
        conn.execute('CREATE SCHEMA IF NOT EXISTS neonatal_archive')
        conn.execute('REVOKE ALL ON SCHEMA neonatal_archive FROM PUBLIC, anon, authenticated')
        conn.execute('CREATE TABLE IF NOT EXISTS neonatal_archive.files (name text PRIMARY KEY, content_gzip bytea NOT NULL, sha256 text NOT NULL, runtime boolean NOT NULL)')
        conn.execute('REVOKE ALL ON neonatal_archive.files FROM PUBLIC, anon, authenticated')
        for path in sorted(paths):
            raw = path.read_bytes()
            json.loads(raw)
            name = path.relative_to(root).as_posix()
            runtime = name in RUNTIME_NAMES or name in {'static/' + n for n in STATIC_FILES}
            conn.execute('INSERT INTO neonatal_archive.files (name, content_gzip, sha256, runtime) VALUES (%s, %s, %s, %s) ON CONFLICT (name) DO UPDATE SET content_gzip=excluded.content_gzip, sha256=excluded.sha256, runtime=excluded.runtime', (name, gzip.compress(raw), hashlib.sha256(raw).hexdigest(), runtime))
            print('Uploaded:', name, flush=True)
        print('All files uploaded; transaction committing.')
    print('Done. Local originals were not modified.')

if __name__ == '__main__':
    main()
