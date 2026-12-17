import unittest
from src.financial_extractor import (
    parse_number,
    extract_financial_data,
    calculate_financial_ratios,
)


class TestFinancialExtractor(unittest.TestCase):

    def setUp(self):
        self.sample = """
        2025 2024 2023
        Revenue 1250.0 1080.0 920.0
        Gross profit 812.5 680.4 561.2
        Operating income 300.0 220.0 155.0
        Net income 207.0 150.0 102.75
        Total assets 900.0 785.0 680.0
        Total liabilities 450.0 435.0 425.0
        """

    def test_parse_standard_number(self):
        self.assertEqual(parse_number("1,250.0"), 1250.0)

    def test_parse_negative_number(self):
        self.assertEqual(parse_number("(437.5)"), -437.5)

    def test_parse_currency_number(self):
        self.assertEqual(parse_number("$1,250.0"), 1250.0)

    def test_extract_revenue(self):
        result = extract_financial_data(self.sample)
        self.assertEqual(
            result["metrics"]["Revenue"]["records"][0]["value"],
            1250.0,
        )

    def test_extract_gross_profit(self):
        result = extract_financial_data(self.sample)
        self.assertEqual(
            result["metrics"]["Gross Profit"]["records"][0]["value"],
            812.5,
        )

    def test_extract_operating_profit(self):
        result = extract_financial_data(self.sample)
        self.assertEqual(
            result["metrics"]["Operating Profit"]["records"][0]["value"],
            300.0,
        )

    def test_extract_net_income(self):
        result = extract_financial_data(self.sample)
        self.assertEqual(
            result["metrics"]["Net Income"]["records"][0]["value"],
            207.0,
        )

    def test_extract_total_assets(self):
        result = extract_financial_data(self.sample)
        self.assertEqual(
            result["metrics"]["Total Assets"]["records"][0]["value"],
            900.0,
        )

    def test_extract_total_liabilities(self):
        result = extract_financial_data(self.sample)
        self.assertEqual(
            result["metrics"]["Total Liabilities"]["records"][0]["value"],
            450.0,
        )

    def test_reporting_years(self):
        result = extract_financial_data(self.sample)
        self.assertEqual(
            result["years"],
            ["2025", "2024", "2023"],
        )

    def test_calculate_ratios(self):
        result = extract_financial_data(self.sample)
        ratios = calculate_financial_ratios(result["metrics"])

        self.assertIsNotNone(ratios)
        self.assertGreater(len(ratios), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
