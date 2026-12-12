import unittest
from pathlib import Path
import server

class RequestedYearAndLabels(unittest.TestCase):
    def test_year_range_includes_1945_without_fabricated_values(self):
        self.assertEqual(server.YEARS[0],1945)
        self.assertIn(1945,server.year_range({'from':['1945'],'to':['1951']}))
        self.assertTrue(all(1945 not in values for values in server.VALUES.values()))

    def test_development_option_says_all(self):
        text=(Path(__file__).resolve().parents[1]/'static/index.html').read_text(encoding='utf8')
        self.assertIn('<option value="all">全部</option>',text)
        self.assertIn('<span id="development-label">全部</span>',text)

if __name__=='__main__':unittest.main()
