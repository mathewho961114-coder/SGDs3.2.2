import unittest
from causes import select_causes

class CausesTests(unittest.TestCase):
    def test_exact_country_year_and_age_only(self):
        rows = [dict(SpatialDim='JPN', TimeDim=2023, Dim1='SEX_BTSX', Dim2='AGEGROUP_DAYS0-27', Dim3='CHILDCAUSE_CH10', NumericValue=12, Low=10, High=14), dict(SpatialDim='JPN', TimeDim=2022, Dim1='SEX_BTSX', Dim2='AGEGROUP_DAYS0-27', Dim3='CHILDCAUSE_CH10', NumericValue=99), dict(SpatialDim='JPN', TimeDim=2023, Dim1='SEX_BTSX', Dim2='AGEGROUP_YEARS0-4', Dim3='CHILDCAUSE_CH10', NumericValue=88)]
        result = select_causes(rows, 'JPN', 2023)
        self.assertEqual([x['value'] for x in result], [12])
        self.assertEqual(result[0]['age'], '0–27 天')
    def test_missing_is_empty(self):
        self.assertEqual(select_causes([], 'TWN', 2023), [])
