import unittest
from causes import fetch_causes

class WhoEarlyLate(unittest.TestCase):
    def test_merged_age_groups(self):
        for code,year,totals in [('CAN',1970,[4505,512]),('CAN',1978,[2435,454]),('HKG',1988,[257,90]),('HKG',1996,[107,33])]:
            with self.subTest(code=code,year=year):
                data=fetch_causes(code,year)
                self.assertEqual(data['age_format'],'early_late')
                self.assertEqual(data['age_totals'],totals)
                self.assertEqual([sum(r['age_values'][i] for r in data['rows']) for i in range(2)],totals)
                self.assertEqual([r['value'] for r in data['age_rows']],totals)
                self.assertIn('無法區分出生當天',data['age_note'])

if __name__=='__main__':unittest.main()
