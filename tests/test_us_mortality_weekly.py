import unittest
from causes import fetch_causes

class USMortalityWeeklyTests(unittest.TestCase):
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
