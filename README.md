# Annual Report Financial Analyst

A Python and Streamlit application that extracts key financial information from annual reports and presents financial performance through tables, charts, financial ratios, and automated insights.

## Project Overview

This project explores how Python can be used to automate parts of financial statement analysis. Users can upload an annual report in PDF format and review extracted financial metrics across reporting years.

## Features

- Upload PDF annual reports.
- Extract financial figures and supporting evidence.
- Compare financial metrics across reporting years.
- Calculate key financial ratios.
- Visualise revenue and profitability trends.
- Generate automated financial insights.
- Export extracted financial data as CSV.

## Technology Stack

- Python
- Streamlit
- Pandas
- Matplotlib
- PyPDF

## Project Structure

- app/ — Streamlit application.
- src/ — Financial extraction and analysis logic.
- tests/ — Automated unit tests.
- data/ — Project data directories.
- eval/ — Evaluation scripts.
- requirements.txt — Python dependencies.

## Installation

Open PowerShell in the project directory.

Create a virtual environment:

    python -m venv .venv

Activate it:

    .\.venv\Scripts\Activate.ps1

Install dependencies:

    pip install -r requirements.txt

## Run the Application

    python -m streamlit run app/streamlit_app.py

Open the local address displayed in the terminal, usually http://localhost:8501.

## Run Tests

    python -m unittest discover -s tests -v

## Financial Metrics

The prototype aims to extract:

- Revenue
- Gross Profit
- Operating Profit
- Net Income
- Total Assets
- Total Liabilities
- Operating Cash Flow
- Total Debt

It also calculates selected profitability, growth, and leverage ratios.

## Validation

The application has been tested using a synthetic annual report created for development and testing purposes. The test report contains multiple years of financial figures, allowing extracted values and calculated ratios to be checked against known expected results.

The current unit test suite contains four tests covering number parsing and financial data extraction.

## Limitations

This is a portfolio prototype, not a production-grade financial reporting system. PDF layouts, table structures, accounting terminology, and number formats vary between companies. Extracted figures should be checked against the original report before being used for financial decisions.

The application does not replace professional financial analysis or accounting review.

## Future Improvements

- Improve extraction from complex PDF tables.
- Add support for more financial statement formats.
- Expand automated evaluation against labelled reports.
- Improve handling of currencies, units, and reporting periods.
- Add more financial ratios and analytical comparisons.

## Disclaimer

This project is for educational and portfolio demonstration purposes only. It is not investment advice.
