import unittest
from causes import fetch_causes

class USMortalityWeeklyTests(unittest.TestCase):
    def test_all_cdc_years_disclose_unspecified_age(self):
        for year in range(2013,2025):
            with self.subTest(year=year):
                note=fetch_causes('USA',year)['age_note']
                self.assertIn('日數未明',note)
                self.assertIn('週數未明',note)
    def test_2013_national_counts_match_cdc(self):
        data=fetch_causes('USA',2013)
        self.assertEqual(data['weekly_totals'],[12875,1389,905,698])
        self.assertEqual(sum(data['weekly_totals']),15867)
        self.assertEqual(len(data['rows']),102)
        self.assertEqual([sum(r['weekly_values'][i] for r in data['rows']) for i in range(4)],data['weekly_totals'])
        self.assertTrue(all(r['cause'] != r['original_cause'] for r in data['rows']))
    def test_2014_2015_national_counts_match_cdc(self):
        for year,totals,n in [(2014,[12756,1387,886,691],104),(2015,[12567,1442,950,693],103)]:
            with self.subTest(year=year):
                data=fetch_causes('USA',year)
                self.assertEqual(data['source_kind'],'USA_MORT_WEEKLY')
                self.assertEqual(data['weekly_totals'],totals)
                self.assertEqual(len(data['rows']),n)
                self.assertEqual([sum(r['weekly_values'][i] for r in data['rows']) for i in range(4)],totals)
                self.assertTrue(all(r['cause'] != r['original_cause'] for r in data['rows']))
                self.assertIn('日數未明',data['age_note'])
                self.assertIn('週數未明',data['age_note'])
    def test_2016_2017_national_counts_match_cdc(self):
        for year,totals in [(2016,[12359,1401,878,644]),(2017,[11981,1403,790,647])]:
            with self.subTest(year=year):
                data=fetch_causes('USA',year)
                self.assertEqual(data['source_kind'],'USA_MORT_WEEKLY')
                self.assertEqual(data['weekly_totals'],totals)
                self.assertEqual(len(data['rows']),103)
                self.assertEqual([sum(r['weekly_values'][i] for r in data['rows']) for i in range(4)],totals)
                self.assertTrue(all(r['cause'] != r['original_cause'] for r in data['rows']))
                self.assertIn('週數未明',data['age_note'])
    def test_2018_national_counts_match_cdc(self):
        data=fetch_causes('USA',2018)
        self.assertEqual(data['source_kind'],'USA_MORT_WEEKLY')
        self.assertEqual(data['weekly_totals'],[11562,1349,786,592])
        self.assertEqual(sum(data['weekly_totals']),14289)
        self.assertEqual(len(data['rows']),96)
        self.assertEqual([sum(r['weekly_values'][i] for r in data['rows']) for i in range(4)],data['weekly_totals'])
        self.assertTrue(all(r['cause'] != r['original_cause'] for r in data['rows']))
        self.assertIn('週數未明',data['age_note'])
    def test_2019_national_counts_match_cdc(self):
        data=fetch_causes('USA',2019)
        self.assertEqual(data['source_kind'],'USA_MORT_WEEKLY')
        self.assertEqual(data['weekly_totals'],[11125,1370,717,589])
        self.assertEqual(sum(data['weekly_totals']),13801)
        self.assertEqual(len(data['rows']),102)
        self.assertEqual([sum(r['weekly_values'][i] for r in data['rows']) for i in range(4)],data['weekly_totals'])
        self.assertTrue(all(r['cause'] != r['original_cause'] for r in data['rows']))
    def test_2020_national_counts_match_cdc(self):
        data=fetch_causes('USA',2020)
        self.assertEqual(data['source_kind'],'USA_MORT_WEEKLY')
        self.assertEqual(data['weekly_totals'],[10348,1225,706,577])
        self.assertEqual(sum(data['weekly_totals']),12856)
        self.assertEqual(len(data['rows']),96)
        self.assertEqual([sum(r['weekly_values'][i] for r in data['rows']) for i in range(4)],data['weekly_totals'])
        self.assertTrue(all(r['cause'] != r['original_cause'] for r in data['rows']))
    def test_2024_national_resident_counts(self):
        data=fetch_causes('USA',2024)
        self.assertEqual(data['source_kind'],'USA_MORT_WEEKLY')
        self.assertEqual(data['weekly_totals'],[10395,1487,763,601])
        self.assertEqual(len(data['rows']),97)
        self.assertEqual([sum(r['weekly_values'][i] for r in data['rows']) for i in range(4)],data['weekly_totals'])
        by_code={r['code']:r['weekly_values'] for r in data['rows']}
        self.assertEqual(by_code['US130-089'],[2092,52,18,9])
        self.assertEqual(by_code['US130-106'],[258,192,71,57])
        self.assertIn('週數未明',data['age_note'])

    def test_2023_national_resident_counts(self):
        data=fetch_causes('USA',2023)
        self.assertEqual(data['source_kind'],'USA_MORT_WEEKLY')
        self.assertEqual(data['weekly_totals'],[10202,1425,834,620])
        self.assertEqual(len(data['rows']),98)
        self.assertEqual(sum(data['weekly_totals']),13081)
        self.assertEqual([sum(r['weekly_values'][i] for r in data['rows']) for i in range(4)],data['weekly_totals'])
        self.assertTrue(all(r['cause'] != r['original_cause'] for r in data['rows']))
