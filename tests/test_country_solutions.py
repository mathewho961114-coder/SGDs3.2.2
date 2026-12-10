import unittest
import server


class CountrySolutionTests(unittest.TestCase):
    def test_each_selected_country_year_has_six_topic_specific_solutions(self):
        response = server.api_recommendations({'code': ['AUS'], 'year': ['2023']})
        solutions = [item['country_solution'] for item in response['recommendations']]
        self.assertEqual(len(solutions), 6)
        self.assertTrue(all(len(s['actions']) >= 2 for s in solutions))
        self.assertEqual(len({s['actions'][0] for s in solutions}), 6)
        self.assertTrue(all(s['country_code'] == 'AUS' and s['year'] == 2023 for s in solutions))

    def test_evidence_keeps_actual_year_and_country_and_has_source(self):
        response = server.api_recommendations({'code': ['AUS'], 'year': ['2023']})
        result = next(r for r in response['recommendations'] if r['id'] == 'birth-readiness')['country_solution']
        self.assertTrue(result['evidence'])
        self.assertTrue(all(e['country_code'] == 'AUS' and e['source_url'].startswith('https://') for e in result['evidence']))
        self.assertTrue(all(e['status_label'] and e['year'] for e in result['evidence']))

    def test_missing_data_has_no_invented_observations(self):
        response = server.api_recommendations({'code': ['HKG'], 'year': ['1951']})
        result = next(r for r in response['recommendations'] if r['id'] == 'quality-and-data')['country_solution']
        self.assertEqual([], result['evidence'])
        self.assertIn('待查', result['evidence_notice'])

    def test_each_region_can_use_every_year_in_the_dataset(self):
        for _, code in server.REGIONS:
            for year in (min(server.YEARS), max(server.YEARS)):
                with self.subTest(code=code, year=year):
                    result = server.api_recommendations({'code': [code], 'year': [str(year)]})
                    self.assertEqual(6, len(result['recommendations']))
                    self.assertTrue(all(item['country_solution']['year'] == year for item in result['recommendations']))

