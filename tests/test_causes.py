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


class UnicefEstimateIntegrationTests(unittest.TestCase):
    def test_north_korea_estimate_has_source_and_no_weekly_claim(self):
        result = fetch_causes('PRK', 2024)
        self.assertEqual(result['source_kind'], 'UNICEF_CACODE')
        self.assertEqual(len(result['rows']), 11)
        self.assertTrue(all(row['age'] == '0–27 天（模型估計）' for row in result['rows']))
        self.assertIn('非實際死亡登記', result['source_note'])
        self.assertIn('不能推算各週', result['age_note'])
        self.assertEqual(next(row['value'] for row in result['rows'] if row['code'] == 'CONGENITAL'), 940.0)

    def test_official_weekly_data_takes_precedence(self):
        result = fetch_causes('JPN', 2024)
        self.assertEqual(result['source_kind'], 'JPN_WEEKLY')
        self.assertEqual(len(result['weekly_totals']), 4)


class TaiwanAgeDistributionTests(unittest.TestCase):
    def test_2023_age_counts_do_not_claim_causes_or_weekly_breakdown(self):
        result = fetch_causes('TWN', 2023)
        self.assertEqual(result['source_kind'], 'TWN_AGE_STUDY')
        self.assertEqual([row['value'] for row in result['age_rows']], [198, 114, 65])
        self.assertEqual(result['rows'], [])
        self.assertIn('不能推算四週死因', result['age_note'])

    def test_existing_2021_cause_data_keeps_priority(self):
        result = fetch_causes('TWN', 2021)
        self.assertEqual(result['source_kind'], 'CURATED')
        self.assertEqual(sum(row['value'] for row in result['rows']), 425)


class US2011MortalityTests(unittest.TestCase):
    def test_2011_weekly_causes_match_published_neonatal_total(self):
        result = fetch_causes('USA', 2011)
        self.assertEqual(result['source_kind'], 'USA_MORT_WEEKLY')
        self.assertEqual(result['weekly_totals'], [12927, 1430, 989, 689])
        self.assertEqual(sum(result['weekly_totals']), 16035)
        self.assertEqual([sum(row['weekly_values'][i] for row in result['rows']) for i in range(4)], result['weekly_totals'])
        self.assertIn('週數未明', result['age_note'])


class US2010MortalityTests(unittest.TestCase):
    def test_2010_weekly_causes_match_published_total(self):
        result = fetch_causes('USA', 2010)
        self.assertEqual(result['source_kind'], 'USA_MORT_WEEKLY')
        self.assertEqual(result['weekly_totals'], [12893, 1489, 1019, 787])
        self.assertEqual(sum(result['weekly_totals']), 16188)
        self.assertEqual([sum(row['weekly_values'][i] for row in result['rows']) for i in range(4)], result['weekly_totals'])
        self.assertIn('週數未明', result['age_note'])


class US2008MortalityTests(unittest.TestCase):
    def test_2008_weekly_causes_match_published_total(self):
        result = fetch_causes('USA', 2008)
        self.assertEqual(result['source_kind'], 'USA_MORT_WEEKLY')
        self.assertEqual(result['weekly_totals'], [14629, 1671, 1077, 834])
        self.assertEqual(sum(result['weekly_totals']), 18211)
        self.assertEqual([sum(row['weekly_values'][i] for row in result['rows']) for i in range(4)], result['weekly_totals'])
        self.assertIn('週數未明', result['age_note'])


class US2009MortalityTests(unittest.TestCase):
    def test_2009_weekly_causes_match_published_total(self):
        result = fetch_causes('USA', 2009)
        self.assertEqual(result['source_kind'], 'USA_MORT_WEEKLY')
        self.assertEqual(result['weekly_totals'], [13762, 1618, 1007, 868])
        self.assertEqual(sum(result['weekly_totals']), 17255)
        self.assertEqual([sum(row['weekly_values'][i] for row in result['rows']) for i in range(4)], result['weekly_totals'])
        self.assertIn('週數未明', result['age_note'])


class Japan2004And2005Tests(unittest.TestCase):
    def test_new_official_weekly_years(self):
        for year, expected in ((2004, [1184, 190, 142, 106]), (2005, [1091, 202, 124, 93])):
            with self.subTest(year=year):
                result = fetch_causes('JPN', year)
                self.assertEqual(result['source_kind'], 'JPN_WEEKLY')
                self.assertEqual(result['weekly_totals'], expected)
                self.assertEqual([sum(row['weekly_values'][i] for row in result['rows']) for i in range(4)], expected)
                self.assertIn('外因代碼', result['source_note'])


class Japan1999And2000Tests(unittest.TestCase):
    def test_official_early_weekly_data(self):
        for year, expected in ((1999, [1535, 263, 195, 144]), (2000, [1519, 277, 178, 132])):
            with self.subTest(year=year):
                result = fetch_causes('JPN', year)
                self.assertEqual(result['source_kind'], 'JPN_WEEKLY')
                self.assertEqual(result['weekly_totals'], expected)
                self.assertEqual([sum(row['weekly_values'][i] for row in result['rows']) for i in range(4)], expected)


class Australia2025MortalityTests(unittest.TestCase):
    def test_official_categories_do_not_double_count_subcategories(self):
        result = fetch_causes('AUS', 2025)
        self.assertEqual(result['source_kind'], 'ABS_NEONATAL')
        self.assertEqual(sum(row['value'] for row in result['rows']), 784)
        self.assertEqual(next(row['value'] for row in result['rows'] if row['code'] == 'P01'), 136)
        self.assertEqual(next(row['value'] for row in result['rows'] if row['code'] == 'OTHER_REMAINDER'), 192)
        self.assertIn('不能推算各週', result['age_note'])
