"""Read split archive sections without merging them into a large file."""
import hashlib
import json
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from split_file_store import data_file_bytes

BASE = ROOT
ARCHIVE_DIR = ROOT / 'data' / 'archive'


def _read_verified(entry):
    filename = entry['file']
    if Path(filename).name != filename:
        raise ValueError('Invalid split file path')
    path = (ARCHIVE_DIR if filename == 'WHO全球健康估計資料.json' else BASE) / filename
    contents = data_file_bytes(path)
    if hashlib.sha256(contents).hexdigest() != entry['sha256']:
        raise ValueError(f'File checksum mismatch: {path.name}')
    return json.loads(contents)


def archive_index():
    return json.loads((ARCHIVE_DIR / '各國資料整合.json').read_text(encoding='utf8'))


def iter_who_rows():
    index = archive_index()['datasets']['原始檔整理']['who_neonatal_original_rows']['rows']
    total = 0
    for part in index['parts']:
        rows = _read_verified(part)['rows']
        if len(rows) != part['rows']:
            raise ValueError(f'Row count mismatch: {part["file"]}')
        total += len(rows)
        yield from rows
    if total != index['total_rows']:
        raise ValueError('Total row count mismatch')


def read_health_estimates():
    entry = archive_index()['datasets']['原始檔整理']['ghe_2023_research.xlsx']
    return _read_verified(entry)


def iter_cacode_research_rows():
    """Read the separate research dataset without mixing it with WHO raw rows."""
    entry = archive_index()['datasets']['原始檔整理']['who_cacode_neonatal_vr_research']
    data = _read_verified(entry)
    fields, rows = data['fields'], data['rows']
    if data['format'] != entry['format'] or len(rows) != entry['rows']:
        raise ValueError('Research data format or row count mismatch')
    for row in rows:
        if len(row) != len(fields):
            raise ValueError('Research data field count mismatch')
        yield dict(zip(fields, row))


def iter_cacode_va_studies():
    """Yield individual research samples with their related cause records."""
    entry = archive_index()['datasets']['原始檔整理']['who_cacode_neonatal_va_research']
    data = _read_verified(entry)
    if data['format'] != entry['format']:
        raise ValueError('Verbal-autopsy data format mismatch')
    def read_table(name, expected):
        table = data[name]
        fields, rows = table['fields'], table['rows']
        if len(rows) != expected or any(len(row) != len(fields) for row in rows):
            raise ValueError(f'Verbal-autopsy {name} table mismatch')
        return [dict(zip(fields, row)) for row in rows]
    studies = read_table('studies', entry['studies'])
    causes = read_table('causes', entry['rows'])
    by_id = {study['recnr']: [] for study in studies}
    if len(by_id) != len(studies):
        raise ValueError('Duplicate study identifier')
    for cause in causes:
        if cause['recnr'] not in by_id:
            raise ValueError('Cause references missing study')
        by_id[cause['recnr']].append(cause)
    for study in studies:
        yield {'study': study, 'causes': by_id[study['recnr']]}
