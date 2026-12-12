import unittest
from causes import fetch_causes

class WhoThreeCharacter(unittest.TestCase):
    def test_belgium_age_and_cause_totals(self):
        for year,totals in [(1998,[117,162,100]),(1999,[108,159,83])]:
            with self.subTest(year=year):
                data=fetch_causes('BEL',year)
                self.assertEqual(data['source_kind'],'WHO_MDB')
                self.assertIn('三字符',data['source_note'])
                self.assertEqual(data['age_totals'],totals)
                self.assertEqual([sum(r['age_values'][i] for r in data['rows']) for i in range(3)],totals)

if __name__ == '__main__':unittest.main()
