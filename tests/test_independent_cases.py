import unittest
import server


class IndependentCaseTests(unittest.TestCase):
    def get_case(self, code, year, topic):
        result = server.api_recommendations({'code': [code], 'year': [str(year)]})
        return next(row for row in result['recommendations'] if row['id'] == topic)['researched_recommendation']

    def test_hong_kong_each_year_keeps_published_value(self):
        for year, value in [(2017, '31.6%'), (2022, '31.6%'), (2023, '32.6%'), (2024, '31.5%')]:
            with self.subTest(year=year):
                case = self.get_case('HKG', year, 'warmth-and-feeding')
                self.assertIn(value, case['finding'])
                self.assertIn(str(year), case['finding'])

    def test_survey_period_and_exact_matching(self):
        case = self.get_case('PRK', 2017, 'early-postnatal-follow-up')
        self.assertIn('調查前兩年', case['finding'])
        self.assertIn('98.6%', case['finding'])
        self.assertIsNone(self.get_case('PRK', 2016, 'early-postnatal-follow-up'))

    def test_quality_case_does_not_conflate_stillbirths(self):
        case = self.get_case('AUS', 2023, 'quality-and-data')
        self.assertIn('687', case['finding'])
        self.assertIn('死胎', case['finding'])
        self.assertTrue(all(source['url'].startswith('https://') for source in case['sources']))

    def test_taiwan_2022_and_2023_all_six_topics_have_independent_cases(self):
        for year in (2022, 2023):
            result = server.api_recommendations({'code': ['TWN'], 'year': [str(year)]})
            with self.subTest(year=year):
                self.assertEqual(6, len(result['recommendations']))
                self.assertTrue(all(row['researched_recommendation'] for row in result['recommendations']))

    def test_regional_case_never_claims_to_cover_entire_country(self):
        case = self.get_case('AUS', 2023, 'warmth-and-feeding')
        self.assertIn('新南威爾士州', case['finding'])
        self.assertIn('全國', case['finding'])
        case = self.get_case('GBR', 2023, 'quality-and-data')
        self.assertIn('英格蘭及威爾斯', case['finding'])

    def test_australia_discharge_case_is_not_mislabelled_as_followup_coverage(self):
        case = self.get_case('AUS', 2023, 'early-postnatal-follow-up')
        self.assertIn('2.5', case['finding'])
        self.assertIn('不是', case['finding'])

