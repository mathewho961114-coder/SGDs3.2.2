import unittest
from causes import fetch_causes


class WHOHistoricalDataTests(unittest.TestCase):
    def test_historical_national_counts_reconcile(self):
        expected = {('CAN', 2000): [722, 240, 231],
                    ('AUS', 1998): [425, 224, 202],
                    ('DEU', 1998): [823, 855, 523],
                    ('HKG', 2001): [17, 45, 20],
                    ('DNK', 1994): [100, 135, 40]}
        for (country, year), totals in expected.items():
            with self.subTest(country=country, year=year):
                data = fetch_causes(country, year)
                self.assertEqual(data['source_kind'], 'WHO_MDB')
                self.assertEqual(data['age_totals'], totals)
                self.assertEqual([sum(row['age_values'][i] for row in data['rows']) for i in range(3)], totals)
