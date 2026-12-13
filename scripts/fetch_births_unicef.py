"""Fetch annual birth estimates for the configured 18 regions from UNICEF SDMX."""
import argparse
from datetime import datetime, timezone
from decimal import Decimal
import json
from pathlib import Path
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET

CODES = ('AUS','AUT','BEL','CAN','DNK','FRA','DEU','GRC','ITA','JPN','PRK','KOR','CHN','TWN','HKG','MAC','GBR','USA')
URL = 'https://sdmx.data.unicef.org/ws/public/sdmxapi/rest/data/UNICEF,GLOBAL_DATAFLOW,1.0/' + '+'.join(CODES) + '.DM_BRTS...'

def fetch():
    request = Request(URL, headers={'User-Agent': 'SDG322-neonatal-dashboard/1.0', 'Accept': 'application/xml'})
    with urlopen(request, timeout=90) as response:
        xml = response.read()
    records = {}
    for series in ET.fromstring(xml).iter('Series'):
        code = series.attrib.get('REF_AREA')
        if code not in CODES or code in records or series.attrib.get('INDICATOR') != 'DM_BRTS':
            raise ValueError('Unexpected or duplicate series: ' + str(code))
        years = {}
        for obs in series:
            a = obs.attrib
            if a.get('UNIT_MEASURE') != 'PS' or a.get('UNIT_MULTIPLIER') != '3' or a.get('AGE') != '_T':
                raise ValueError('Unexpected observation unit or age: ' + str(a))
            year = a['TIME_PERIOD']
            number = Decimal(a['OBS_VALUE']) * 1000
            if year in years or not year.isdigit() or number < 0 or number != int(number):
                raise ValueError('Unexpected or duplicate observation: ' + code + ':' + year)
            years[year] = int(number)
        records[code] = years
    if set(records) != set(CODES) or not all(records.values()):
        raise ValueError('Missing requested countries/regions or empty series')
    return {'source':'UNICEF SDMX DM_BRTS; UN World Population Prospects 2024', 'source_url':'https://population.un.org/wpp/', 'api_url':URL, 'retrieved_utc':datetime.now(timezone.utc).isoformat(), 'unit':'persons', 'kind':'estimate', 'records':records}

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=Path(__file__).resolve().parents[1]/'static'/'births.json')
    args = parser.parse_args()
    result = fetch()
    if args.output.exists():
        previous = json.loads(args.output.read_text(encoding='utf-8')).get('records', {})
        if any(not set(years).issubset(result['records'].get(code, {})) for code, years in previous.items()):
            raise SystemExit('Refusing to overwrite: new response is missing existing observations')
    payload = json.dumps(result, ensure_ascii=False, separators=(',', ':'))
    if len(payload.encode('utf-8')) > 25_000_000:
        raise SystemExit('Refusing to write a file larger than 25 MB')
    args.output.write_text(payload, encoding='utf-8')
    print(f"Updated {len(result['records'])} regions, {sum(map(len,result['records'].values()))} observations: {args.output}")
