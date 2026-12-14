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
from split_file_store import data_file_exists, data_file_text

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
    result = dict(read_cause_data()['japan'])
    for filename in ('WHO新生兒資料-26.json', 'WHO新生兒資料-27.json', 'WHO新生兒資料-35.json', 'WHO新生兒資料-36.json'):
        path = Path(__file__).resolve().parent / filename
        if not data_file_exists(path):
            continue
        extra = json.loads(data_file_text(path, encoding='utf-8'))
        if extra.get('format') != 'japan-neonatal-weekly-v1' or extra.get('country_code') != 'JPN':
            raise ValueError('日本死亡登記分檔格式錯誤')
        for year, record in extra['years'].items():
            if year in result and result[year] != record:
                raise ValueError('日本死亡登記年份重複且內容不同')
            result[year] = record
    return result

@lru_cache(maxsize=1)
def canada_weekly_snapshot():
    return read_cause_data()['canada']

@lru_cache(maxsize=1)
def usa_mortality_weekly_snapshot():
    result = dict(read_cause_data()['usa'])
    for filename in ('WHO新生兒資料-25.json', 'WHO新生兒資料-31.json', 'WHO新生兒資料-32.json', 'WHO新生兒資料-33.json', 'WHO新生兒資料-34.json'):
        path = Path(__file__).resolve().parent / filename
        if not data_file_exists(path):
            continue
        extra = json.loads(data_file_text(path, encoding='utf-8'))
        if extra.get('format') != 'usa-mortality-weekly-v1' or extra.get('country_code') != 'USA':
            raise ValueError('美國死亡登記分檔格式錯誤')
        year = str(extra['year'])
        if year in result and result[year] != extra['record']:
            raise ValueError('美國死亡登記年份重複且內容不同')
        result[year] = extra['record']
    return result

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

@lru_cache(maxsize=1)
def unicef_neonatal_causes():
    """Load published CA CODE neonatal estimates separately from registered deaths."""
    path = Path(__file__).resolve().parent / 'WHO新生兒資料-29.json'
    if not data_file_exists(path):
        return {}
    data = json.loads(data_file_text(path, encoding='utf-8'))
    if data.get('format') != 'unicef-cacode-neonatal-estimates-v1':
        raise ValueError('UNICEF 新生兒死因估計分檔格式錯誤')
    fields = data['fields']
    labels = data['metadata']['cause_labels']
    records = {}
    seen = set()
    for values in data['rows']:
        row = dict(zip(fields, values))
        key = (row['country_code'], int(row['year']))
        cause = row['cause_code']
        unique = (*key, cause)
        if unique in seen or cause not in labels:
            raise ValueError('UNICEF 新生兒死因估計包含重複或未知死因')
        seen.add(unique)
        value = row['estimated_deaths']
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
            continue
        records.setdefault(key, []).append({'cause': labels[cause], 'code': cause, 'age': '0–27 天（模型估計）',
                                           'value': value, 'low': row['lower_bound'], 'high': row['upper_bound']})
    return records

@lru_cache(maxsize=1)
def taiwan_age_deaths():
    path = Path(__file__).resolve().parent / 'WHO新生兒資料-30.json'
    if not data_file_exists(path):
        return {}
    data = json.loads(data_file_text(path, encoding='utf-8'))
    if data.get('format') != 'taiwan-neonatal-age-and-historical-causes-v1' or data.get('country_code') != 'TWN':
        raise ValueError('台灣新生兒日齡資料分檔格式錯誤')
    results = {}
    for year, day0, days1_6, days7_27 in data['age_data']['rows']:
        if year in results or any(isinstance(n, bool) or not isinstance(n, int) or n < 0 for n in (day0, days1_6, days7_27)):
            raise ValueError('台灣新生兒日齡資料重複或無效')
        results[year] = [day0, days1_6, days7_27]
    return results

@lru_cache(maxsize=1)
def australia_neonatal_snapshot():
    path = Path(__file__).resolve().parent / 'WHO新生兒資料-37.json'
    if not data_file_exists(path):
        return {}
    data = json.loads(data_file_text(path, encoding='utf-8'))
    if data.get('format') != 'australia-neonatal-causes-v1' or data.get('country_code') != 'AUS':
        raise ValueError('澳洲新生兒死因分檔格式錯誤')
    return data['years']

def _fetch_causes(code, year):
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
    age_counts = taiwan_age_deaths().get(int(year)) if code == 'TWN' else None
    if age_counts is not None:
        source = 'https://pmc.ncbi.nlm.nih.gov/articles/PMC12495697/'
        return {'status':'ok', 'source_kind':'TWN_AGE_STUDY', 'rows':[],
                'age_rows':[{'cause':label, 'value':value} for label, value in
                            zip(('出生當天', '出生後 1–6 天', '出生後 7–27 天'), age_counts)],
                'source':source,
                'source_note':'日齡死亡人數來自研究表 3，研究使用台灣衛生福利部死因統計；此表未提供死因分類。',
                'age_note':'各日齡區間為所有死因死亡人數，並非各死因的日齡交叉；不能推算四週死因及人數。',
                'source_links':[{'title':'研究表 3：台灣逐年新生兒死亡日齡', 'url':source}]}
    australian = australia_neonatal_snapshot().get(str(year)) if code == 'AUS' else None
    if australian:
        return {'status':'ok', **australian}
    estimate_rows = unicef_neonatal_causes().get((code, int(year)))
    if estimate_rows:
        return {'status':'ok', 'source_kind':'UNICEF_CACODE',
                'rows':sorted(estimate_rows, key=lambda row: -row['value']),
                'source':'https://childmortality.org/causes-of-death/data',
                'source_note':'UNICEF／UN IGME CA CODE 模型估計，非實際死亡登記人數；不同死因的人數經四捨五入，合計可能與總人數不同。估計與死亡登記不可相加。',
                'age_note':'資料僅提供出生後 0–27 天死因估計，未提供逐週或逐日交叉，不能推算各週死因。',
                'source_links':[{'title':'UNICEF CA CODE 死因資料介面', 'url':'https://childmortality.org/causes-of-death/data'},
                                {'title':'估計方法與不確定性', 'url':'https://www.bmj.com/content/393/bmj-2025-088686'}]}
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

@lru_cache(maxsize=1)
def neonatal_estimates():
    path = Path(__file__).resolve().parent / 'WHO新生兒資料-28.json'
    if not data_file_exists(path):
        return {}
    data = json.loads(data_file_text(path, encoding='utf-8'))
    if data.get('format') != 'who-gho-cm03-neonatal-estimates-v1':
        raise ValueError('WHO 新生兒死亡估計分檔格式錯誤')
    fields = data['fields']
    records = {}
    for values in data['rows']:
        row = dict(zip(fields, values))
        key = (row['SpatialDim'], int(row['TimeDim']))
        if key in records:
            raise ValueError('WHO 新生兒死亡估計有重複國家與年份')
        records[key] = {'value':row['NumericValue'], 'low':row['Low'], 'high':row['High'],
                        'source':'https://www.who.int/data/gho/data/indicators/indicator-details/GHO/number-of-neonatal-deaths',
                        'api':'https://ghoapi.azureedge.net/api/CM_03'}
    return records

def fetch_causes(code, year):
    result = _fetch_causes(code, year)
    estimate = neonatal_estimates().get((code, int(year)))
    return {**result, 'neonatal_total_estimate': estimate} if estimate is not None else result
