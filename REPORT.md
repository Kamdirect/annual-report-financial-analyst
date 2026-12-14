# Financial Analysis Methodology and Evaluation

## 1. Project Objective

The objective is to develop a Python application that extracts selected financial metrics from annual report PDFs and presents them in a format that supports financial performance analysis.

## 2. Extraction Methodology

The application uses PDF text extraction and keyword-based financial metric identification.

The extractor identifies financial information using predefined metric names and aliases. It parses numerical values and associates extracted records with reporting years and supporting text evidence.

## 3. Financial Metrics

The prototype targets the following metrics:

- Revenue
- Gross Profit
- Operating Profit
- Net Income
- Total Assets
- Total Liabilities
- Operating Cash Flow
- Total Debt

## 4. Financial Ratio Analysis

The dashboard calculates selected financial ratios, including:

- Gross Profit Margin
- Operating Profit Margin
- Net Profit Margin
- Revenue Growth
- Net Income Growth
- Debt-to-Assets Ratio

These ratios help assess profitability, growth, and leverage.

## 5. Testing and Validation

The application was tested using a synthetic annual report for a fictional company.

The test report contains financial information for multiple reporting years. Expected figures were compared with the extracted results and dashboard calculations.

The automated unit test suite contains four tests covering:

- Standard numerical parsing.
- Negative numerical parsing.
- Currency-prefixed numerical parsing.
- Financial data extraction.

All four tests passed in the latest test run.

## 6. Limitations

The current extractor uses predefined keywords and text-based parsing. It may not correctly interpret every annual report layout, complex financial table, accounting label, or numerical format.

PDF text extraction can also lose table structure and the relationship between figures and reporting periods.

Extracted financial information should therefore be checked against the original annual report.

## 7. Future Development

Potential improvements include:

- More robust financial table extraction.
- Support for additional reporting formats.
- Better treatment of currencies and reporting units.
- Expanded automated evaluation using labelled reports.
- Additional financial metrics and ratios.

## 8. Conclusion

This project demonstrates a practical application of Python for financial document processing and financial performance analysis. It provides a foundation for further development towards more reliable automated financial analysis.

## Disclaimer

This is an educational portfolio project. It is not a substitute for professional accounting, auditing, or investment advice.
