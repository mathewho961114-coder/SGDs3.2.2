import unittest
from causes import fetch_causes

class Icd9History(unittest.TestCase):
    def test_checked_country_years_and_categories(self):
        for code, year, totals in [
            ('CAN', 1986, [1085, 492, 332]),
            ('AUS', 1979, [963, 464, 260]),
            ('GRC', 2013, [76, 95, 77]),
            ('JPN', 1979, [3086, 3815, 1689]),
            ('HKG', 1985, [24, 272, 83]),
        ]:
            with self.subTest(code=code, year=year):
                data = fetch_causes(code, year)
                self.assertEqual(data['source_kind'], 'WHO_MDB')
                self.assertIn('ICD-9', data['source_note'])
                self.assertEqual(data['age_totals'], totals)
                self.assertEqual([sum(row['age_values'][i] for row in data['rows']) for i in range(3)], totals)
                self.assertTrue(any('ICD-9 BTL B45' in row['cause'] for row in data['rows']))

if __name__ == '__main__':
    unittest.main()
