import unittest
from who_mortality import build_snapshot


def row(cause, sex, counts, **changes):
    data = {'Country':'3160', 'Admin1':'', 'SubDiv':'', 'Year':'2023',
            'List':'104', 'Cause':cause, 'Sex':sex, 'IM_Frmat':'01',
            **{f'IM_Deaths{i}': str(n) for i, n in enumerate(counts, 1)}}
    return dict(data, **changes)


class WhoMortalityTests(unittest.TestCase):
    def test_matches_total_and_includes_unknown_sex(self):
        rows = [row('AAA','1',[1,2,3]), row('P070','1',[1,2,3]),
                row('AAA','9',[0,1,0]), row('P070','9',[0,1,0])]
        data = build_snapshot(rows)['JPN']['2023']
        self.assertEqual(data['age_totals'], [1,3,3])
        self.assertEqual(data['rows'][0]['value'], 7)
        self.assertEqual(data['rows'][0]['age_values'], [1,3,3])

    def test_mismatch_and_infant_only_are_excluded(self):
        rows = [row('AAA','1',[1,0,0]), row('P070','1',[0,0,0]),
                row('AAA','2',[2,0,0], Year='2022', IM_Frmat='08')]
        self.assertEqual(build_snapshot(rows), {})

    def test_blank_age_counts_are_not_interpreted_as_zero(self):
        rows = [row('AAA','1',[1,0,0]), row('P070','1',[1,0,0], IM_Deaths2='')]
        self.assertEqual(build_snapshot(rows), {})

    def test_assault_is_distinct_from_accidental_injury(self):
        from who_mortality import category
        self.assertIn('他人加害', category('Y04'))
        self.assertIn('其他外因', category('W19'))
