import unittest
from causes import fetch_causes

class JapanWeeklyTests(unittest.TestCase):
    def test_four_week_counts_reconcile_with_national_totals(self):
        expected = {2007: [1052, 170, 112, 100], 2008: [969, 161, 119, 82], 2009: [874, 166, 121, 93], 2010: [878, 120, 94, 75], 2011: [824, 152, 103, 68], 2012: [790, 104, 90, 81], 2013: [752, 106, 93, 75], 2014: [711, 101, 68, 72], 2015: [665, 115, 58, 64], 2016: [677, 93, 56, 49], 2017: [626, 80, 74, 53], 2018: [614, 63, 62, 62], 2019: [578, 80, 61, 36], 2020: [552, 55, 55, 42], 2021: [506, 67, 49, 36],
                    2022: [466, 58, 37, 48], 2023: [461, 53, 46, 40],
                    2024: [485, 67, 50, 35], 2025: [433, 43, 56, 43]}
        for year, totals in expected.items():
            with self.subTest(year=year):
                result = fetch_causes('JPN', year)
                self.assertEqual(result['source_kind'], 'JPN_WEEKLY')
                self.assertEqual(result['weekly_totals'], totals)
                self.assertEqual([sum(row['weekly_values'][i] for row in result['rows']) for i in range(4)], totals)
                self.assertEqual(sum(row['value'] for row in result['rows']), sum(totals))

    def test_national_data_not_used_for_other_countries(self):
        self.assertNotEqual(fetch_causes('USA', 2023)['source_kind'], 'JPN_WEEKLY')






