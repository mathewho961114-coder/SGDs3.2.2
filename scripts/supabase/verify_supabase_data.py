from pathlib import Path
import gzip, hashlib, os, sys
from getpass import getpass
import psycopg
from data_source_files import source_files

root = Path(__file__).resolve().parents[2]
url = os.environ.get('DATABASE_URL') or getpass('Supabase session pooler URL (hidden): ')
expected = {name: hashlib.sha256(raw).hexdigest() for name,raw in source_files(root)}
with psycopg.connect(url, connect_timeout=15, gssencmode='disable', sslmode='require') as conn:
    rows = conn.execute('SELECT name, content_gzip, sha256 FROM neonatal_archive.files ORDER BY name')
    seen = set()
    failures = []
    for name, blob, stored_sha in rows:
        if name not in expected: continue
        seen.add(name)
        remote_sha = hashlib.sha256(gzip.decompress(bytes(blob))).hexdigest()
        if remote_sha != stored_sha or remote_sha != expected[name]: failures.append(name)
    missing = set(expected) - seen
    if missing or failures:
        print('Verification FAILED')
        print('Missing:', ', '.join(sorted(missing)))
        print('Different:', ', '.join(sorted(failures)))
        raise SystemExit(1)
    print(f'VERIFIED: {len(seen)} files match local originals')
    size = conn.execute('SELECT pg_size_pretty(pg_database_size(current_database()))').fetchone()[0]
    print('Database size:', size)
