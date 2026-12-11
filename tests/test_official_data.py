import unittest
import server

class OfficialDataTests(unittest.TestCase):
    def test_metadata_loads(self):
        self.assertTrue(server.api_meta()["regions"])
    def test_national_indicators_keep_source_and_year(self):
        result=server.api_official({'code':['TWN'],'year':['2023']})
        self.assertTrue(result['context_indicators'])
        self.assertTrue(all(r['source_url'].startswith('https://') for r in result['context_indicators']))
        self.assertTrue(all(r['year'] and r['indicator_name'] for r in result['context_indicators']))
        self.assertNotIn('topics',result)
    def test_empty_and_invalid_selection(self):
        self.assertEqual(server.api_official({})['context_indicators'],[])
        with self.assertRaises(ValueError): server.api_official({'code':['ZZZ'],'year':['2023']})
