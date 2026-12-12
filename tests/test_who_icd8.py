import unittest
from causes import fetch_causes

class Icd8History(unittest.TestCase):
    def test_age_and_cause_totals(self):
        for code, year, totals in [
            ('CAN',1969,[3086,1528,524]), ('AUS',1968,[1768,1050,288]),
            ('DNK',1993,[118,77,46]), ('JPN',1968,[4300,9393,4633]),
            ('HKG',1972,[79,674,195]),
        ]:
            with self.subTest(code=code,year=year):
                data=fetch_causes(code,year)
                self.assertEqual(data['source_kind'],'WHO_MDB')
                self.assertIn('ICD-8',data['source_note'])
                self.assertEqual(data['age_totals'],totals)
                self.assertEqual([sum(r['age_values'][i] for r in data['rows']) for i in range(3)],totals)
                self.assertTrue(any('ICD-8 A13' in r['cause'] for r in data['rows']))

if __name__ == '__main__':
    unittest.main()
