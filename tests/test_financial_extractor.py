import unittest
from src.financial_extractor import parse_number, extract_financial_data


class TestFinancialExtractor(unittest.TestCase):

    def test_parse_standard_number(self):
        self.assertEqual(parse_number("1,250.0"), 1250.0)

    def test_parse_negative_number(self):
        self.assertEqual(parse_number("(437.5)"), -437.5)

    def test_parse_currency_number(self):
        self.assertEqual(parse_number("$1,250.0"), 1250.0)

    def test_extract_financial_data(self):
        text = """
        2025 2024 2023
        Revenue 1,250.0 1,080.0 920.0
        Gross profit 812.5 680.4 561.2
        Operating income 300.0 220.0 155.0
        Net income 207.0 150.0 102.75
        Total assets 900.0 785.0 680.0
        Total liabilities 450.0 435.0 425.0
        """

        result = extract_financial_data(text)
        metrics = result["metrics"]

        self.assertEqual(metrics["Revenue"]["records"][0]["value"], 1250.0)
        self.assertEqual(metrics["Gross Profit"]["records"][0]["value"], 812.5)
        self.assertEqual(metrics["Operating Profit"]["records"][0]["value"], 300.0)
        self.assertEqual(metrics["Net Income"]["records"][0]["value"], 207.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
