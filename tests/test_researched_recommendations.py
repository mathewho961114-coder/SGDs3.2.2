import unittest
import server


class ResearchedRecommendationTests(unittest.TestCase):
    def test_research_matches_exact_country_year_and_topic(self):
        result = server.api_recommendations({'code': ['KOR'], 'year': ['2023']})
        rows = {item['id']: item['researched_recommendation'] for item in result['recommendations']}
        self.assertIn('7.7%', rows['preterm-small-newborns']['finding'])
        self.assertIsNone(rows['birth-readiness'])
        for code, year in [('KOR', '2022'), ('AUS', '2019')]:
            result = server.api_recommendations({'code': [code], 'year': [year]})
            self.assertTrue(all(item['researched_recommendation'] is None for item in result['recommendations']))
