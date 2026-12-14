"""Build a checked neonatal snapshot from WHO Mortality Database CSV archives.

Source: https://www.who.int/data/data-collection-tools/who-mortality-database/
The WHO raw files are for non-commercial use; this project's grouping and
interpretation are its own, not WHO's. Do not redistribute the raw archives.
"""
import collections
import csv
import io
import json
import re
import sys
import zipfile
from pathlib import Path

COUNTRIES = {'2090':'CAN', '3068':'CHN', '3070':'TWN', '3083':'PRK',
             '3090':'HKG', '3160':'JPN', '3325':'KOR', '4010':'AUT',
             '4020':'BEL', '4050':'DNK', '4080':'FRA', '4085':'DEU',
             '4140':'GRC', '4180':'ITA', '4308':'GBR', '5020':'AUS'}
SOURCE = 'https://www.who.int/data/data-collection-tools/who-mortality-database/'


def category(code):
    prefix, number = code[0], int(code[1:3])
    if prefix == 'P':
        if number <= 4: return '母體、胎盤及生產併發症（P00–P04）'
        if number == 7: return '早產及低出生體重（P07）'
        if 20 <= number <= 21: return '出生缺氧及窒息（P20–P21）'
        if 22 <= number <= 29: return '新生兒呼吸及心血管疾病（P22–P29）'
        if number == 35: return '先天性病毒感染（P35）'
        if number == 36: return '新生兒細菌性敗血症（P36）'
        if 37 <= number <= 39: return '其他新生兒感染（P37–P39）'
        if 50 <= number <= 54: return '新生兒出血（P50–P54）'
        return '其他圍產期狀況（P 其他）'
    if prefix == 'Q': return '先天異常及染色體異常（Q00–Q99）'
    if (prefix == 'A' and 80 <= number <= 89) or (prefix == 'B' and number <= 34):
        return '病毒感染（A80–A89、B00–B34）'
    if prefix in ('A', 'B'): return '其他感染及寄生蟲疾病（A、B 其他）'
    if (prefix == 'X' and number >= 85) or (prefix == 'Y' and number <= 9):
        return '他人加害（X85–Y09）'
    if prefix in ('V', 'W', 'X', 'Y'): return '其他外因及傷害（V–Y 其他）'
    if prefix == 'R': return '症狀、徵候及未明原因（R00–R99）'
    return '其他疾病（其餘 ICD-10 類別）'


def build_snapshot(rows):
    groups = collections.defaultdict(lambda: {'totals': {}, 'parts': collections.defaultdict(lambda: [0, 0, 0]), 'sums': collections.defaultdict(lambda: [0, 0, 0]), 'invalid': False})
    for r in rows:
        if (r.get('Country') not in COUNTRIES or r.get('Admin1') or r.get('SubDiv') or
            r.get('List') != '104' or r.get('IM_Frmat') != '01' or r.get('Sex') not in ('1', '2', '9')):
            continue
        cause, sex = r.get('Cause', ''), r['Sex']
        if cause != 'AAA' and not re.fullmatch(r'[A-Z][0-9]{2}[0-9A-Z]?', cause):
            continue
        key = (COUNTRIES[r['Country']], r['Year'])
        group = groups[key]
        try:
            if any(r.get(f'IM_Deaths{i}') in ('', None) for i in (1, 2, 3)): raise ValueError()
            values = [int(r[f'IM_Deaths{i}']) for i in (1, 2, 3)]
            if any(n < 0 for n in values): raise ValueError()
        except ValueError:
            group['invalid'] = True
            continue
        if cause == 'AAA':
            if sex in group['totals']: group['invalid'] = True
            group['totals'][sex] = values
        else:
            label = category(cause)
            for i, value in enumerate(values):
                group['parts'][label][i] += value
                group['sums'][sex][i] += value
    result = {}
    for (code, year), group in groups.items():
        if group['invalid'] or not group['totals'] or set(group['totals']) != set(group['sums']): continue
        if any(group['totals'][sex] != group['sums'][sex] for sex in group['totals']): continue
        totals = [sum(v[i] for v in group['totals'].values()) for i in range(3)]
        if not sum(totals): continue
        parts = [{'cause': label, 'code': label, 'value': sum(v), 'age_values': v,
                  'age': f'當天：{v[0]}；1–6 天：{v[1]}；7–27 天：{v[2]}', 'low': None, 'high': None}
                 for label, v in group['parts'].items() if sum(v)]
        result.setdefault(code, {})[year] = {'rows': sorted(parts, key=lambda r: -r['value']), 'age_totals': totals}
    return result


def archive_rows(paths):
    for path in paths:
        with zipfile.ZipFile(path) as archive:
            with archive.open(archive.namelist()[0]) as raw:
                yield from csv.DictReader(io.TextIOWrapper(raw, encoding='utf-8-sig', newline=''))


if __name__ == '__main__':
    snapshot = build_snapshot(archive_rows(sys.argv[1:]))
    from cause_store import update_cause_data
    update_cause_data('who', snapshot)
    for country, years in sorted(snapshot.items()): print(country, ', '.join(sorted(years)))
