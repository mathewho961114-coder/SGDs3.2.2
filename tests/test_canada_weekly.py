import unittest
from causes import fetch_causes

class CanadaWeeklyTests(unittest.TestCase):
    def test_national_cause_rows_reconcile(self):
        result = fetch_causes('CAN', 1997)
        self.assertEqual(result['source_kind'], 'CAN_WEEKLY')
        self.assertEqual(len(result['rows']), 77)
        self.assertEqual(result['weekly_totals'], [1127, 115, 76, 40])
        self.assertEqual([sum(r['weekly_values'][i] for r in result['rows']) for i in range(4)], result['weekly_totals'])
        by_cause = {row['cause']:row['weekly_values'] for row in result['rows']}
        self.assertEqual(by_cause['妊娠期短及低出生體重相關障礙'], [152,1,2,0])
        self.assertEqual(by_cause['周產期特有感染'], [22,8,6,2])
