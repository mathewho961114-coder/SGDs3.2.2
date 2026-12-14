import os, gzip, hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PREFIXES = ('WHO新生兒資料-', 'WHO省分一級行政區新生兒資料-')
STATIC_FILES = ('provincial-causes.json', 'cdc-state-partial.json', 'germany-first-week-partial.json')
RUNTIME_NAMES = {'死亡原因資料.json', 'WHO省分一級行政區新生兒資料-01.json'} | {f'WHO新生兒資料-{n:02}.json' for n in range(25, 41)}

def restore():
    if os.environ.get('SUPABASE_DATA_ENABLED') != '1':
        return
    url = os.environ.get('DATABASE_URL')
    if not url:
        raise RuntimeError('SUPABASE_DATA_ENABLED requires DATABASE_URL')
    import psycopg
    with psycopg.connect(url, connect_timeout=15, gssencmode='disable', sslmode='require') as conn:
        rows = conn.execute('SELECT name, content_gzip, sha256 FROM neonatal_archive.files WHERE runtime = true').fetchall()
    data = {name: (bytes(blob), sha) for name, blob, sha in rows}
    missing = (RUNTIME_NAMES | {'static/' + n for n in STATIC_FILES}) - data.keys()
    if missing:
        raise RuntimeError('Database incomplete: ' + ', '.join(sorted(missing)))
    for name, (blob, expected) in data.items():
        path = ROOT / name
        if path.resolve().parent not in (ROOT.resolve(), (ROOT / 'static').resolve()):
            raise ValueError('Invalid archive path')
        raw = gzip.decompress(blob)
        if hashlib.sha256(raw).hexdigest() != expected:
            raise ValueError('Checksum mismatch: ' + name)
        path.parent.mkdir(parents=True, exist_ok=True)
        temp = path.with_name(path.name + '.download-tmp')
        temp.write_bytes(raw)
        os.replace(temp, path)
