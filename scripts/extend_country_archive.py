"""Add traceable, non-overlapping raw-source extracts to an existing package."""
import csv
import datetime
import hashlib
import io
import json
import sys
import zipfile
from pathlib import Path

import openpyxl
from pypdf import PdfReader


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def clean(value):
    if isinstance(value, (datetime.date, datetime.datetime, datetime.time)):
        return value.isoformat()
    return value


def workbook(path):
    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    sheets = {}
    for sheet in book:
        # Some source files contain an incorrect dimension of A1:A1.
        if sheet.max_row == 1 and sheet.max_column == 1:
            sheet.reset_dimensions()
        rows = []
        for index, cells in enumerate(sheet.iter_rows(values_only=True), 1):
            populated = [[col, clean(value)] for col, value in enumerate(cells, 1) if value is not None]
            if populated:
                rows.append([index, populated])
        sheets[sheet.title] = rows
    return {'encoding': 'rows: [row_number, [[column_number, value], ...]]; positions start at 1',
            'sheets': sheets, 'note': '儲存格為試算表快取值，保留原始表頭、註腳與數值；不同年齡層或胎兒死亡不可當成新生兒死亡。'}


def extract_who(paths):
    fields = ['Country', 'Admin1', 'SubDiv', 'Year', 'List', 'Cause', 'Sex', 'Frmat', 'IM_Frmat',
              'IM_Deaths1', 'IM_Deaths2', 'IM_Deaths3', 'IM_Deaths4']
    rows, seen, duplicates = [], set(), 0
    for path in paths:
        with zipfile.ZipFile(path) as z, z.open(z.namelist()[0]) as raw:
            for record in csv.DictReader(io.TextIOWrapper(raw, encoding='utf-8-sig', newline='')):
                if record['IM_Frmat'] != '01' or not any(record.get(f'IM_Deaths{i}') for i in range(1, 5)):
                    continue
                row = tuple(record.get(field, '') for field in fields)
                if row in seen:
                    duplicates += 1
                    continue
                seen.add(row)
                rows.append(row)
    return {'fields': fields, 'rows': rows, 'duplicates_removed': duplicates,
            'note': 'WHO 原始紀錄，保留性別、地區、死因清單及年齡格式；IM_Frmat=01 才使用，含出生當天、1–6 天、7–27 天及 28–364 天。總計與細項可能互相重疊，不可直接加總。'}


def main():
    source, input_path, output = map(Path, sys.argv[1:])
    data = json.loads(input_path.read_text(encoding='utf-8'))
    raw = {}
    file_names = ['australia_perinatal_2025.xlsx', 'ghe_2023_research.xlsx', 'insee_national_2025.zip',
                  'who_codes.zip', 'who_country_codes.zip', 'who_mortality_2013_2016.zip',
                  'who_mortality_2017_2020.zip', 'who_mortality.zip', 'who_morticd10_part6.zip',
                  'canada_1997_official.pdf', 'who_documentation.zip',
                  *[f'us_mortality_{year}_dictionary.pdf' for year in (2019, 2021, 2022, 2023, 2024)],
                  'us_mortality_2023.zip', 'us_mortality_2024.zip']
    for n in ['australia_perinatal_2025.xlsx', 'ghe_2023_research.xlsx']:
        print('workbook', n, flush=True)
        raw[n] = workbook(source / n)
    print('WHO', flush=True)
    raw['who_neonatal_original_rows'] = extract_who([source / n for n in
        ['who_mortality_2013_2016.zip', 'who_mortality_2017_2020.zip', 'who_mortality.zip']])
    with zipfile.ZipFile(source / 'who_codes.zip') as z, z.open(z.namelist()[0]) as f:
        raw['who_country_codes'] = list(csv.DictReader(io.TextIOWrapper(f, encoding='utf-8-sig', newline='')))
    with zipfile.ZipFile(source / 'insee_national_2025.zip') as z:
        tables = {}
        for n in z.namelist():
            with z.open(n) as f:
                table = csv.reader(io.TextIOWrapper(f, encoding='utf-8-sig', newline=''), delimiter=';')
                fields = next(table)
                seen, rows, removed = set(), [], 0
                for row in table:
                    key = tuple(row)
                    if key in seen:
                        removed += 1
                    else:
                        seen.add(key)
                        rows.append(row)
                tables[n] = {'fields': fields, 'rows': rows, 'duplicates_removed': removed}
        raw['insee_tables'] = {'tables': tables, 'note': '法國死亡統計原表含所有年齡；1 歲以下不等於 28 天以下。'}
    print('PDF', flush=True)
    pdfs = ['canada_1997_official.pdf', *[f'us_mortality_{year}_dictionary.pdf' for year in (2019, 2021, 2022, 2023, 2024)]]
    raw['pdf_page_text'] = {}
    for n in pdfs:
        reader = PdfReader(source / n)
        raw['pdf_page_text'][n] = [{'page': i + 1, 'text': page.extract_text() or ''} for i, page in enumerate(reader.pages)]
    with zipfile.ZipFile(source / 'who_documentation.zip') as z:
        reader = PdfReader(io.BytesIO(z.read(z.namelist()[0])))
        raw['pdf_page_text']['who_documentation.zip'] = [{'page': i + 1, 'text': p.extract_text() or ''} for i,p in enumerate(reader.pages)]
    data['datasets']['原始檔整理'] = raw
    data['原始檔來源'] = {n: {'sha256': sha(source / n)} for n in file_names}
    data['原始檔來源']['who_country_codes.zip']['duplicate_of'] = 'who_codes.zip'
    data['原始檔來源']['who_morticd10_part6.zip']['duplicate_of'] = 'who_mortality.zip'
    assert sha(source/'who_country_codes.zip') == sha(source/'who_codes.zip')
    assert sha(source/'who_morticd10_part6.zip') == sha(source/'who_mortality.zip')
    data['limitations'] = [
        '美國 2023 與 2024 年逐筆死亡檔已整理為既有 USA 逐週死因快照；此檔不重複列入數十億位元組的逐筆全齡紀錄。',
        '美國 2019、2021、2022 PDF 是資料字典，無對應完整死亡資料檔。未完成下載不納入。',
        'PDF 為逐頁文字擷取，表格欄位可能錯位；加拿大 1997 逐週資料以既有已整理快照為準。',
        '不同來源的年齡、估計與實際觀測、性別、死因層級及地區定義不同，不得逕行相加或拆成四週。',
        '美國 7–13 天組包含來源中週齡有紀錄但日齡未明的個案；請參考原始來源與專案說明。',
        '國家年度建議為資料驅動的查核草稿，並非官方處方。',
    ]
    data['deduplication'] = '原 JSON 依同清單完整物件去重；WHO 與 INSEE 原表依全部選取欄位逐列去重；位元相同的壓縮檔只解析一次。不同來源及統計口徑不合併。'
    print('write', flush=True)
    with output.open('w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, separators=(',', ':'))
    print('done', output.stat().st_size, 'WHO rows', len(raw['who_neonatal_original_rows']['rows']), flush=True)


if __name__ == '__main__':
    main()
