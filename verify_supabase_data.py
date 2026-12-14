import gzip
import hashlib
import os
from getpass import getpass
from pathlib import Path
import psycopg
from data_bootstrap import PREFIXES, STATIC_FILES

root = Path(__file__).resolve().parent
url = os.environ.get('DATABASE_URL') or getpass('Supabase session pooler URL (hidden): ')
paths = [p for p in root.iterdir() if p.is_file() and p.suffix == '.json' and (p.name == '死亡原因資料.json' or p.name.startswith(PREFIXES))]
paths += [root / 'static' / n for n in STATIC_FILES]
expected = {p.relative_to(root).as_posix(): p for p in paths}
with psycopg.connect(url, connect_timeout=15, gssencmode='disable', sslmode='require') as conn:
    rows = conn.execute('SELECT name, content_gzip, sha256 FROM neonatal_archive.files ORDER BY name')
    seen = set()
    failures = []
    for name, blob, stored_sha in rows:
        if name not in expected:
            continue
        seen.add(name)
        local_sha = hashlib.sha256(expected[name].read_bytes()).hexdigest()
        remote_sha = hashlib.sha256(gzip.decompress(bytes(blob))).hexdigest()
        if remote_sha != stored_sha or remote_sha != local_sha:
            failures.append(name)
    missing = set(expected) - seen
    if missing or failures:
        print('Verification FAILED')
        print('Missing:', ', '.join(sorted(missing)))
        print('Different:', ', '.join(sorted(failures)))
        raise SystemExit(1)
    print(f'VERIFIED: {len(seen)} files match local originals')
    size = conn.execute("SELECT pg_size_pretty(pg_database_size(current_database()))").fetchone()[0]
    print('Database size:', size)
