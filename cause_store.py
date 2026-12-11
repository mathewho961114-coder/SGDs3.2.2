"""Read and update the consolidated cause data."""
import json
import os
import tempfile
from pathlib import Path
from functools import lru_cache

PATH = Path(__file__).resolve().parent / "死亡原因資料.json"

@lru_cache(maxsize=1)
def read_cause_data():
    return json.loads(PATH.read_text(encoding="utf-8"))

def update_cause_data(section, value):
    data = json.loads(PATH.read_text(encoding="utf-8"))
    if section not in data:
        raise KeyError(section)
    data[section] = value
    fd, name = tempfile.mkstemp(dir=PATH.parent, prefix=".causes-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(data, stream, ensure_ascii=False, separators=(",", ":"))
        os.replace(name, PATH)
    finally:
        if os.path.exists(name):
            os.unlink(name)
    read_cause_data.cache_clear()
