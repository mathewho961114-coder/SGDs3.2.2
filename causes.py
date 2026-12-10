"""WHO cause-of-death estimates, restricted to the neonatal age group."""
import json
import math
import urllib.error
import urllib.parse
import urllib.request

API = 'https://ghoapi.azureedge.net/api/MORT_100'
SOURCE = 'https://www.who.int/data/gho/data/indicators/indicator-details/gho/number-of-deaths'
CAUSES = {'CH10':'早產', 'CH11':'出生窒息及產傷', 'CH12':'新生兒敗血症及其他感染', 'CH15':'先天異常', 'CH17':'傷害', 'CH19':'其他感染及非傳染性疾病', 'CH2':'愛滋病毒／愛滋病', 'CH3':'腹瀉疾病', 'CH5':'破傷風', 'CH6':'麻疹', 'CH7':'腦膜炎／腦炎', 'CH8':'瘧疾', 'CH9':'急性下呼吸道感染', 'CH18':'結核病', 'CH20':'嚴重急性營養不良'}

# CDC linked birth/infant death file, 2023 period data, documentation table 5.
# Published weighted counts can differ by one when rounded independently.
CDC_2023 = [
    ('Q00–Q99', '先天畸形及染色體異常', 2856, 2258, 598),
    ('P07', '短孕期及低出生體重', 2845, 2736, 109),
    ('P01', '孕期母體併發症影響新生兒', 1136, 1115, 21),
    ('R95', '嬰兒猝死症候群', 184, 36, 148),
    ('V01–X59', '意外事故（非故意傷害）', 122, 27, 94),
    ('P02', '胎盤、臍帶及胎膜併發症', 548, 513, 35),
    ('P36', '新生兒細菌性敗血症', 598, 260, 338),
    ('P22', '新生兒呼吸窘迫', 443, 351, 91),
    ('I00–I99', '循環系統疾病', 66, 35, 31),
    ('P50–P52, P54', '新生兒出血', 334, 247, 86),
    ('OTHER', '其他死因', 3982, 2647, 1335),
]
CDC_SOURCE = 'https://ftp.cdc.gov/pub/Health_Statistics/NCHS/Dataset_Documentation/DVS/period-cohort-linked/23PE22CO_linkedUG.pdf#page=77'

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
    if code == 'USA' and year == 2023:
        rows = [{'code': c, 'cause': name, 'value': count,
                 'age': f'0–6 天：{early}；7–27 天：{late}', 'low': None, 'high': None}
                for c, name, count, early, late in CDC_2023]
        return {'status': 'ok', 'source_kind': 'CDC', 'rows': rows, 'source': CDC_SOURCE}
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
