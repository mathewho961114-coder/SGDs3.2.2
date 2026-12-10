import unittest
import server


class CountryYearSpecificTests(unittest.TestCase):
    def test_exact_year_record_contains_matching_evidence(self):
        result = server.api_recommendations({'code': ['TWN'], 'year': ['2023']})
        row = next(r for r in result['recommendations'] if r['id'] == 'preterm-small-newborns')
        case = row['country_solution']['specific']
        self.assertEqual(('TWN', 2023), (case['country_code'], case['year']))
        self.assertTrue(case['actions'])
        self.assertTrue(all(e['year'] == 2023 and e['country_code'] == 'TWN' for e in case['evidence']))
        self.assertTrue(all(e['source_url'].startswith('https://') for e in case['evidence']))

    def test_unknown_year_does_not_borrow_another_year(self):
        result = server.api_recommendations({'code': ['TWN'], 'year': ['1951']})
        row = next(r for r in result['recommendations'] if r['id'] == 'preterm-small-newborns')
        self.assertIsNone(row['country_solution']['specific'])

    def test_different_countries_keep_their_own_information(self):
        def case(code):
            r = server.api_recommendations({'code': [code], 'year': ['2023']})
            return next(x for x in r['recommendations'] if x['id'] == 'preterm-small-newborns')['country_solution']['specific']
        self.assertNotEqual(case('TWN')['finding'], case('MAC')['finding'])
        self.assertIn('台灣', case('TWN')['finding'])

