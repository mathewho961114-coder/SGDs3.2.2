from pathlib import Path
import zipfile

PREFIXES = ('WHO新生兒資料-', 'WHO省分一級行政區新生兒資料-')
STATIC_FILES = ('provincial-causes.json', 'cdc-state-partial.json', 'germany-first-week-partial.json')

def source_files(root):
    root = Path(root).resolve()
    archive = root / 'data' / 'archive' / 'WHO原始分檔備份.zip'
    on_disk = {p.name: p for p in root.iterdir() if p.is_file() and p.suffix == '.json' and p.name.startswith(PREFIXES)}
    if archive.is_file():
        with zipfile.ZipFile(archive) as z:
            for name in sorted(z.namelist()):
                if Path(name).name != name or not name.startswith(PREFIXES) or not name.endswith('.json'):
                    raise ValueError('備份內含無效的檔案名稱')
                yield name, on_disk.pop(name).read_bytes() if name in on_disk else z.read(name)
    for name,p in sorted(on_disk.items()):
        yield name,p.read_bytes()
    yield '死亡原因資料.json',(root/'死亡原因資料.json').read_bytes()
    for name in STATIC_FILES:
        yield 'static/'+name,(root/'static'/name).read_bytes()
