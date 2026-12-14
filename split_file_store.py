"""Read original split files from disk or the verified local archive."""
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
ARCHIVE = ROOT / 'data' / 'archive' / 'WHO原始分檔備份.zip'

def data_file_exists(path):
    path = Path(path)
    if path.is_file(): return True
    if path.parent.resolve() != ROOT or not ARCHIVE.is_file(): return False
    with ZipFile(ARCHIVE) as archive:
        return path.name in archive.namelist()

def data_file_bytes(path):
    path = Path(path)
    if path.is_file(): return path.read_bytes()
    if path.parent.resolve() != ROOT or not ARCHIVE.is_file(): raise FileNotFoundError(path)
    with ZipFile(ARCHIVE) as archive:
        try: return archive.read(path.name)
        except KeyError: raise FileNotFoundError(path) from None

def data_file_text(path, encoding='utf-8'):
    return data_file_bytes(path).decode(encoding)
