import unittest
from causes import select_causes, fetch_causes, curated_snapshot

class CausesTests(unittest.TestCase):
    def test_exact_country_year_and_age_only(self):
        rows = [dict(SpatialDim='JPN', TimeDim=2023, Dim1='SEX_BTSX', Dim2='AGEGROUP_DAYS0-27', Dim3='CHILDCAUSE_CH10', NumericValue=12, Low=10, High=14), dict(SpatialDim='JPN', TimeDim=2022, Dim1='SEX_BTSX', Dim2='AGEGROUP_DAYS0-27', Dim3='CHILDCAUSE_CH10', NumericValue=99), dict(SpatialDim='JPN', TimeDim=2023, Dim1='SEX_BTSX', Dim2='AGEGROUP_YEARS0-4', Dim3='CHILDCAUSE_CH10', NumericValue=88)]
        result = select_causes(rows, 'JPN', 2023)
        self.assertEqual([x['value'] for x in result], [12])
        self.assertEqual(result[0]['age'], '0–27 天')
    def test_missing_is_empty(self):
        self.assertEqual(select_causes([], 'TWN', 2023), [])

    def test_us_2023_uses_published_neonatal_counts(self):
        result = curated_snapshot()['USA']['2023']
        self.assertEqual(result['source_kind'], 'CDC')
        self.assertEqual(next(r['value'] for r in result['rows'] if r['code'] == 'P36'), 598)
        self.assertIn('0–6 天：260', next(r['age'] for r in result['rows'] if r['code'] == 'P36'))

    def test_japan_official_neonatal_snapshot(self):
        result = fetch_causes('JPN', 2023)
        self.assertEqual(result['source_kind'], 'JPN_WEEKLY')
        self.assertEqual(result['weekly_totals'], [461, 53, 46, 40])
        self.assertEqual(sum(row['value'] for row in result['rows']), 600)

    def test_taiwan_2021_sources_are_separately_reported(self):
        result = fetch_causes('TWN', 2021)
        self.assertEqual(result['source_kind'], 'CURATED')
        self.assertEqual(sum(r['value'] for r in result['rows']), 425)
        self.assertEqual([r['value'] for r in result['age_rows']], [332, 93])
        self.assertTrue(all(r['age'] == '未提供死因與日齡交叉資料' for r in result['rows']))

    def test_china_distributions_are_percent_not_counts(self):
        result = fetch_causes('CHN', 2018)
        self.assertEqual(result['unit'], '%')
        self.assertEqual(next(r['value'] for r in result['rows'] if r['cause'] == '早產'), 27.3)
        self.assertEqual(result['age_unit'], '每 10 萬活產')
        self.assertEqual([r['value'] for r in result['age_rows']], [274.6, 115.2])

    def test_macao_age_only_is_not_missing_causes_as_zero(self):
        result = fetch_causes('MAC', 2023)
        self.assertEqual(result['rows'], [])
        self.assertEqual([r['value'] for r in result['age_rows']], [5, 2])

    def test_older_estimates_are_labelled_and_do_not_claim_daily_values(self):
        for country in ('CAN', 'PRK'):
            result = fetch_causes(country, 2013)
            self.assertEqual(result['unit'], '%')
            self.assertEqual(result['age_rows'], [])
            self.assertIn('2013', result['source_note'])
            self.assertAlmostEqual(sum(r['value'] for r in result['rows']), 100, delta=.2)
