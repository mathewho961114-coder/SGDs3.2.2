#!/usr/bin/env python3
"""Download the WHO GHO neonatal mortality indicator into a validated snapshot."""

import argparse
import datetime as dt
import json
import math
import os
import tempfile
import urllib.parse
import urllib.request
from pathlib import Path

BASE = Path(__file__).resolve().parent
API = "https://ghoapi.azureedge.net/api/"
INDICATOR = "WHOSIS_000003"
LOCAL_SOURCES = {"TWN", "MAC"}


def get_pages(url):
    seen = set()
    while url:
        parsed = urllib.parse.urlparse(url)
        if (
            parsed.scheme != "https"
            or parsed.netloc != "ghoapi.azureedge.net"
            or url in seen
        ):
            raise ValueError("Unexpected or repeated WHO pagination URL")
        seen.add(url)
        req = urllib.request.Request(
            url,
            headers={
                "Accept": "application/json",
                "User-Agent": "NeonatalMortalityDashboard/1.0",
            },
        )
        with urllib.request.urlopen(req, timeout=60) as response:
            payload = json.load(response)
        if not isinstance(payload.get("value"), list):
            raise ValueError("WHO response has no value array")
        yield from payload["value"]
        next_url = payload.get("@odata.nextLink")
        url = urllib.parse.urljoin(url, next_url) if next_url else None


def parse_rows(rows):
    data = {}
    for row in rows:
        if row.get("SpatialDimType") != "COUNTRY" or row.get("Dim1") not in (
            "SEX_BTSX",
            "BTSX",
        ):
            continue
        code, year, value = (
            row.get("SpatialDim"),
            row.get("TimeDim"),
            row.get("NumericValue"),
        )
        if (
            not isinstance(code, str)
            or len(code) != 3
            or not isinstance(year, int)
            or value is None
        ):
            continue
        values = [value, row.get("Low"), row.get("High")]
        if any(
            x is not None
            and (not isinstance(x, (float, int)) or not math.isfinite(x) or x < 0)
            for x in values
        ):
            raise ValueError("Invalid WHO measurement")
        if (
            values[1] is not None
            and values[2] is not None
            and not values[1] <= value <= values[2]
        ):
            raise ValueError("Invalid uncertainty interval")
        year = str(year)
        previous = data.setdefault(code, {}).get(year)
        if previous is not None and previous != values:
            raise ValueError("Conflicting country/year observations")
        data[code][year] = values
    return data


def atomic_write(path, value):
    with tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=path.parent, delete=False
    ) as out:
        name = out.name
        json.dump(value, out, ensure_ascii=False, indent=2)
        out.write("\n")
    try:
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)


def refresh(base=BASE):
    # Fetch and validate everything before changing the existing data file.
    query = urllib.parse.urlencode(
        {"$filter": "SpatialDimType eq 'COUNTRY' and Dim1 eq 'SEX_BTSX'"}
    )
    data = parse_rows(get_pages(API + INDICATOR + "?" + query))
    if len(data) < 100 or sum(map(len, data.values())) < 1000:
        raise ValueError("WHO response is incomplete; existing snapshot retained")
    old = json.loads((base / "data.json").read_text(encoding="utf-8"))
    missing = sorted(set(old) - LOCAL_SOURCES - set(data))
    if missing:
        raise ValueError("WHO 未回傳既有地區的資料：" + ", ".join(missing))
    # The existing site supports a fixed set of countries. Preserve its scope.
    data = {code: data[code] for code in old if code not in LOCAL_SOURCES}
    for code in LOCAL_SOURCES:
        if code in old:
            data[code] = old[code]
    metadata = {
        "source": "WHO GHO OData",
        "indicator": INDICATOR,
        "source_url": API + INDICATOR,
        "retrieved_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "country_count": len(data),
        "observation_count": sum(map(len, data.values())),
        "note": "台灣與澳門保留原有地方官方統計；WHO 國家資料為模型估計。",
    }
    atomic_write(base / "data.json", data)
    atomic_write(base / "who_snapshot.json", metadata)
    return metadata


if __name__ == "__main__":
    argparse.ArgumentParser(description=__doc__).parse_args()
    try:
        print(json.dumps(refresh(), ensure_ascii=False, indent=2))
    except Exception as exc:
        raise SystemExit(f"WHO 資料更新失敗，原資料保留：{exc}")
