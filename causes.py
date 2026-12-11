"""WHO cause-of-death estimates, restricted to the neonatal age group."""
import json
import math
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from functools import lru_cache
from who_mortality import SOURCE as WHO_MDB_SOURCE
from cause_store import read_cause_data

API = 'https://ghoapi.azureedge.net/api/MORT_100'
SOURCE = 'https://www.who.int/data/gho/data/indicators/indicator-details/gho/number-of-deaths'
CAUSES = {'CH10':'早產', 'CH11':'出生窒息及產傷', 'CH12':'新生兒敗血症及其他感染', 'CH15':'先天異常', 'CH17':'傷害', 'CH19':'其他感染及非傳染性疾病', 'CH2':'愛滋病毒／愛滋病', 'CH3':'腹瀉疾病', 'CH5':'破傷風', 'CH6':'麻疹', 'CH7':'腦膜炎／腦炎', 'CH8':'瘧疾', 'CH9':'急性下呼吸道感染', 'CH18':'結核病', 'CH20':'嚴重急性營養不良'}

@lru_cache(maxsize=1)
def mortality_snapshot():
    return read_cause_data()['who']

@lru_cache(maxsize=1)
def curated_snapshot():
    return read_cause_data()['curated']

@lru_cache(maxsize=1)
def japan_weekly_snapshot():
    return read_cause_data()['japan']

@lru_cache(maxsize=1)
def canada_weekly_snapshot():
    return read_cause_data()['canada']

@lru_cache(maxsize=1)
def usa_mortality_weekly_snapshot():
    return read_cause_data()['usa']

def select_causes(rows, code, year):
    out = []
    for row in rows:
        if (row.get('SpatialDim') != code or row.get('TimeDim') != year or
            row.get('Dim2') != 'AGEGROUP_DAYS0-27' or row.get('Dim1') not in ('SEX_BTSX', 'BTSX', None)):
            continue
        value = row.get('NumericValue')
        if isinstance(value, bool) or not isinstance(value, (float, int)) or not math.isfinite(value) or value < 0:
            continue
        cause = str(row.get('Dim3') or '')
        if cause.startswith('CHILDCAUSE_'):
            cause = cause[len('CHILDCAUSE_'):]
        out.append({'cause': CAUSES.get(cause, cause), 'code': cause, 'age': '0–27 天', 'value': value, 'low': row.get('Low'), 'high': row.get('High')})
    return sorted(out, key=lambda x: -x['value'])

def fetch_causes(code, year):
    weekly = japan_weekly_snapshot().get(str(year)) if code == 'JPN' else None
    if code == 'CAN':
        weekly = canada_weekly_snapshot().get(str(year))
    if code == 'USA':
        weekly = usa_mortality_weekly_snapshot().get(str(year))
    if weekly:
        return {'status':'ok', **weekly}
    curated = curated_snapshot().get(code, {}).get(str(year))
    if curated:
        return {'status': 'ok', **curated}
    snapshot = mortality_snapshot().get(code, {}).get(str(year))
    if snapshot:
        return {'status': 'ok', 'source_kind': 'WHO_MDB', 'source': WHO_MDB_SOURCE, **snapshot}
    query = urllib.parse.urlencode({'$filter': "SpatialDim eq '%s' and TimeDim eq %d and Dim2 eq 'AGEGROUP_DAYS0-27'" % (code, year)})
    req = urllib.request.Request(API + '?' + query, headers={'Accept':'application/json', 'User-Agent':'NeonatalDashboard/1.0'})
    try:
        with urllib.request.urlopen(req, timeout=12) as response:
            payload = json.load(response)
        if not isinstance(payload.get('value'), list) or payload.get('@odata.nextLink'):
            raise ValueError('WHO 回應格式不完整')
        return {'status':'ok', 'rows':select_causes(payload['value'], code, year), 'source':SOURCE}
    except (urllib.error.URLError, TimeoutError, OSError, ValueError, json.JSONDecodeError):
        return {'status':'unavailable', 'rows':[], 'source':SOURCE}
