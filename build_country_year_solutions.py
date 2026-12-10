"""Build traceable country/year/topic drafts from the verified local snapshots.

Drafts are evidence-linked checks, not independently researched policy decisions.
Only exact data years are used; survey years still describe their survey period.
"""
import json
from collections import defaultdict
from pathlib import Path

import server
from question_bank import load_bank

BASE = Path(__file__).resolve().parent
METRIC_ACTIONS = {
    'skilled_birth_pct': '把熟練接生指標依地區及服務對象拆分，另行核查人員訓練與復甦能力。',
    'facility_birth_pct': '檢視機構分娩的地域分布與到院可近性，並另外查證分娩點的照護品質。',
    'physician_midwife_attendance_pct': '依接生人員職別檢視服務分布；職別比例不能直接替代 WHO 熟練能力指標。',
    'early_breastfeeding_1h_pct': '依調查涵蓋期間檢視一小時內開始哺乳的障礙和餵養支持。',
    'immediate_skin_to_skin_pct': '依來源對接觸開始時間及持續時間的定義，查核分娩後支持與記錄。',
    'breastfeeding_at_hospital_discharge_pct': '以來源的出院前餵養分類追蹤家庭支持，勿與住院全程純母乳直接等同。',
    'exclusive_breastfeeding_during_hospital_stay_pct': '查核住院全程純母乳的支持與紀錄，並保留與出院時餵養狀況不同的定義。',
    'low_birthweight_pct': '按胎齡、出生體重及地區追蹤照護與存活，勿將出生體重比例當成死亡原因。',
    'low_birthweight_known_weight_pct': '查核已知出生體重活產的分母與缺漏，再按體重分層檢視照護銜接。',
    'preterm_birth_rate': '按孕週與地區檢視早產兒的分級照護及出院後追蹤。',
    'preterm_birth_known_gestation_pct': '先核對已知孕週活產的分母與缺漏，再追蹤不同孕週的照護銜接。',
    'hygiene_basic_pct': '查核醫療機構整體基本衛生估計的底層資料，再另行蒐集新生兒照護區的現況。',
    'water_basic_pct': '依醫療機構供水估計的涵蓋範圍與來源年核對，並查驗分娩點的實際供水。',
    'waste_basic_pct': '依醫療機構廢棄物處理估計的來源與範圍，檢視分娩及新生兒區的實際流程。',
    'newborn_pnc_2d_pct': '保留調查參考期間，查核出生後兩天內檢查及後續接觸，不把兩天內檢查視為完整追蹤。',
}


def build():
    config = json.loads((BASE / 'country_solutions.json').read_text(encoding='utf-8'))
    bank = load_bank()
    metrics = {q['metric']['id']: q['metric'] for t in bank['topics'] for q in t['questions']}
    metrics.update(bank.get('context_metrics', {}))
    records = json.loads((BASE / 'condition_observations_seed.json').read_text(encoding='utf-8'))['records']
    snapshot = json.loads((BASE / 'country_indicators_seed.json').read_text(encoding='utf-8'))
    for item in snapshot['records']:
        records.append({**item, 'metric_id': 'skilled_birth_pct', 'unit': snapshot['unit'],
                        'data_kind': 'official_series', 'source_title': snapshot['source_title'],
                        'source_url': snapshot['source_url'], 'definition': snapshot['definition'],
                        'period_note': 'WHO 來源所列資料年；若為調查，參考期間以原始來源為準。'})
    grouped = defaultdict(list)
    for row in records:
        if row.get('country_code') in server.NAME and row.get('source_url', '').startswith('https://'):
            grouped[(row['country_code'], row['year'])].append(row)
    cases = []
    for (code, year), rows in sorted(grouped.items()):
        for topic_id, topic in config['topics'].items():
            matches = [r for r in rows if r['metric_id'] in topic['metrics'] and r['metric_id'] in metrics]
            if not matches:
                continue
            evidence = []
            for row in matches:
                evidence.append({key: row.get(key) for key in ('country_code', 'year', 'metric_id', 'value', 'unit', 'data_kind', 'year_type', 'reference_period', 'period_note', 'method_note', 'definition', 'source_title', 'source_url')})
                evidence[-1]['indicator_name'] = metrics[row['metric_id']]['name']
            labels = '；'.join(f"{e['indicator_name']} {e['value']}{e['unit']}" for e in evidence)
            finding = f"{server.NAME[code]}的 {year} 資料年：{labels}。指標的調查期間、估計方法及分母請以來源為準。"
            actions = [METRIC_ACTIONS[e['metric_id']] for e in evidence if e['metric_id'] in METRIC_ACTIONS]
            actions.extend(topic['actions'])
            cases.append({'country_code': code, 'year': year, 'recommendation_id': topic_id,
                          'finding': finding, 'actions': actions, 'evidence': evidence})
    return {'version': 1, 'method': '由本站已核實官方指標依國家、資料年與面向組合的查核草稿，非逐筆獨立研究或官方政策處方；調查與估計須按來源期間及定義判讀。', 'records': cases}


if __name__ == '__main__':
    data = build()
    (BASE / 'country_year_solutions.json').write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f"Wrote {len(data['records'])} evidence-linked cases")
