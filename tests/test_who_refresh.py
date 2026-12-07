import unittest

from who_refresh import parse_rows


class WhoRefreshTests(unittest.TestCase):
    def test_selects_both_sexes_country_and_preserves_interval(self):
        rows = [
            {'SpatialDimType': 'COUNTRY', 'SpatialDim': 'AUS', 'Dim1': 'SEX_BTSX',
             'TimeDim': 2023, 'NumericValue': 2.3, 'Low': 2.1, 'High': 2.5},
            {'SpatialDimType': 'REGION', 'SpatialDim': 'EUR', 'Dim1': 'SEX_BTSX',
             'TimeDim': 2023, 'NumericValue': 3},
            {'SpatialDimType': 'COUNTRY', 'SpatialDim': 'AUS', 'Dim1': 'SEX_MLE',
             'TimeDim': 2023, 'NumericValue': 4},
        ]
        self.assertEqual(parse_rows(rows), {'AUS': {'2023': [2.3, 2.1, 2.5]}})

    def test_rejects_conflicting_values_and_invalid_intervals(self):
        row = {'SpatialDimType': 'COUNTRY', 'SpatialDim': 'AUS', 'Dim1': 'SEX_BTSX',
               'TimeDim': 2023, 'NumericValue': 2.3, 'Low': 2.1, 'High': 2.5}
        with self.assertRaises(ValueError):
            parse_rows([row, dict(row, NumericValue=2.4)])
        with self.assertRaises(ValueError):
            parse_rows([dict(row, Low=3.0)])
