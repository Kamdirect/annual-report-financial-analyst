import streamlit as st
import pandas as pd
from pypdf import PdfReader
from io import BytesIO

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.financial_extractor import (
    analyse_financial_report,
    calculate_financial_ratios
)

st.set_page_config(
    page_title="Annual Report Financial Analyst",
    page_icon="??",
    layout="wide"
)

st.title("?? Annual Report Financial Analyst")
st.caption(
    "Extract financial information, compare performance across years, "
    "and review key financial ratios."
)

# --------------------------------------------------
# Helper functions
# --------------------------------------------------

def extract_pdf_text(uploaded_file):
    """Extract text from an uploaded PDF."""
    reader = PdfReader(BytesIO(uploaded_file.getvalue()))

    page_text = []
    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        if text.strip():
            page_text.append(f"\n--- Page {page_number} ---\n{text}")

    return "\n".join(page_text)


def get_financial_records(metrics):
    """Convert extracted metric records into a tabular format."""
    rows = []

    for metric_name, metric_data in metrics.items():
        records = metric_data.get("records", [])

        for record in records:
            rows.append({
                "Metric": metric_name,
                "Year": str(record.get("year", "")),
                "Value": record.get("value"),
                "Evidence": record.get("evidence", ""),
                "Source line": record.get("source_line", "")
            })

    return pd.DataFrame(rows)


def create_financial_table(records):
    """Create a metric-by-year comparison table."""
    if records.empty:
        return pd.DataFrame()

    table = records.pivot_table(
        index="Metric",
        columns="Year",
        values="Value",
        aggfunc="first"
    )

    return table


def generate_insights(ratios):
    """Generate simple rule-based financial observations."""
    insights = []

    years = list(ratios.keys())

    if not years:
        return ["No financial ratios were available for analysis."]

    latest_year = years[0]
    latest = ratios[latest_year]

    revenue_growth = latest.get("Revenue Growth (%)")
    profit_growth = latest.get("Net Income Growth (%)")
    gross_margin = latest.get("Gross Profit Margin (%)")
    operating_margin = latest.get("Operating Profit Margin (%)")
    debt_ratio = latest.get("Debt to Assets (%)")

    if revenue_growth is not None:
        if revenue_growth > 0:
            insights.append(
                f"Revenue increased by {revenue_growth:.2f}% "
                f"in {latest_year} compared with the previous year."
            )
        elif revenue_growth < 0:
            insights.append(
                f"Revenue decreased by {abs(revenue_growth):.2f}% "
                f"in {latest_year} compared with the previous year."
            )
        else:
            insights.append(
                f"Revenue remained unchanged in {latest_year}."
            )

    if profit_growth is not None:
        if profit_growth > 0:
            insights.append(
                f"Net income increased by {profit_growth:.2f}% "
                f"in {latest_year}."
            )
        elif profit_growth < 0:
            insights.append(
                f"Net income decreased by {abs(profit_growth):.2f}% "
                f"in {latest_year}."
            )

    if revenue_growth is not None and profit_growth is not None:
        if revenue_growth > profit_growth:
            insights.append(
                "Revenue growth was stronger than net income growth. "
                "This may indicate pressure on profitability."
            )
        elif profit_growth > revenue_growth:
            insights.append(
                "Net income grew faster than revenue, suggesting "
                "an improvement in profit conversion."
            )

    if gross_margin is not None:
        insights.append(
            f"Gross profit margin for {latest_year} was "
            f"{gross_margin:.2f}%."
        )

    if operating_margin is not None:
        insights.append(
            f"Operating profit margin for {latest_year} was "
            f"{operating_margin:.2f}%."
        )

    if debt_ratio is not None:
        insights.append(
            f"Debt represented {debt_ratio:.2f}% of total assets "
            f"in {latest_year}."
        )

    if len(years) > 1:
        previous = ratios[years[1]]
        previous_debt = previous.get("Debt to Assets (%)")

        if debt_ratio is not None and previous_debt is not None:
            if debt_ratio < previous_debt:
                insights.append(
                    "The debt-to-assets ratio decreased compared "
                    "with the previous year."
                )
            elif debt_ratio > previous_debt:
                insights.append(
                    "The debt-to-assets ratio increased compared "
                    "with the previous year."
                )

    return insights


# --------------------------------------------------
# Sidebar
# --------------------------------------------------

st.sidebar.header("Upload annual report")

uploaded_file = st.sidebar.file_uploader(
    "Choose a PDF annual report",
    type=["pdf"]
)

st.sidebar.info(
    "Upload a text-based PDF. Scanned PDFs may require OCR, "
    "which is not currently included."
)

st.sidebar.caption(
    "This prototype extracts selected financial metrics using "
    "keyword and text-pattern matching."
)


# --------------------------------------------------
# Main application
# --------------------------------------------------

if uploaded_file is None:
    st.info("Upload a company's annual report PDF to begin.")

    st.subheader("Dashboard capabilities")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("### ?? Financial performance")
        st.write("Review revenue, profit and assets across reporting years.")

    with col2:
        st.markdown("### ?? Financial ratios")
        st.write("Calculate profitability, growth and debt ratios.")

    with col3:
        st.markdown("### ?? Evidence")
        st.write("Review extracted figures and their supporting text.")

    st.warning(
        "The extraction engine is an early prototype. "
        "Always verify extracted figures against the original report."
    )

else:
    st.success(f"Uploaded: {uploaded_file.name}")

    try:
        with st.spinner("Reading and analysing the annual report..."):
            report_text = extract_pdf_text(uploaded_file)

        if not report_text.strip():
            st.error(
                "No readable text was found. This may be a scanned PDF. "
                "OCR support is not currently included."
            )
            st.stop()

        analysis = analyse_financial_report(report_text)
        metrics = analysis.get("metrics", {})
        ratios = calculate_financial_ratios(metrics)

        records = get_financial_records(metrics)
        financial_table = create_financial_table(records)

        if records.empty:
            st.warning(
                "The PDF was read, but no supported financial metrics "
                "were extracted. Try another annual report."
            )
            st.stop()

        years = list(ratios.keys())

        st.divider()
        st.header("Financial performance overview")

        latest_year = years[0] if years else None
        latest = ratios.get(latest_year, {}) if latest_year else {}

        # KPI cards
        kpi_metrics = [
            ("Revenue", "Revenue"),
            ("Gross Profit Margin (%)", "Gross margin"),
            ("Operating Profit Margin (%)", "Operating margin"),
            ("Net Profit Margin (%)", "Net margin")
        ]

        columns = st.columns(4)

        for column, (metric_key, label) in zip(columns, kpi_metrics):
            value = latest.get(metric_key)

            with column:
                if value is not None:
                    if metric_key == "Revenue":
                        st.metric(label, f"{value:,.2f}")
                    else:
                        st.metric(label, f"{value:.2f}%")
                else:
                    st.metric(label, "Not available")

        st.caption(
            f"KPI figures relate to the latest extracted reporting year: "
            f"{latest_year or 'Not identified'}. "
            "Currency and units are shown as extracted; check the original report."
        )

        # Financial comparison
        st.divider()
        st.header("Multi-year financial comparison")

        if not financial_table.empty:
            st.dataframe(
                financial_table.style.format("{:,.2f}", na_rep="—"),
                use_container_width=True
            )

            csv_data = financial_table.to_csv().encode("utf-8")

            st.download_button(
                "Download financial comparison (CSV)",
                data=csv_data,
                file_name="financial_comparison.csv",
                mime="text/csv"
            )

        # Charts
        st.divider()
        st.header("Financial trends")

        chart_col1, chart_col2 = st.columns(2)

        chart_metrics = ["Revenue", "Gross Profit", "Operating Profit", "Net Income"]

        if not records.empty:
            chart_data = records[
                records["Metric"].isin(chart_metrics)
            ].copy()

            chart_data["Value"] = pd.to_numeric(
                chart_data["Value"], errors="coerce"
            )

            chart_data = chart_data.dropna(subset=["Value"])

            if not chart_data.empty:
                chart_data["Year"] = pd.to_numeric(
                    chart_data["Year"], errors="coerce"
                )
                chart_data = chart_data.dropna(subset=["Year"])
                chart_data["Year"] = chart_data["Year"].astype(int)

                with chart_col1:
                    st.subheader("Revenue trend")
                    revenue_data = chart_data[
                        chart_data["Metric"] == "Revenue"
                    ]

                    if not revenue_data.empty:
                        revenue_chart = revenue_data.set_index("Year")[["Value"]]
                        st.line_chart(revenue_chart)
                    else:
                        st.info("Revenue data was not extracted.")

                with chart_col2:
                    st.subheader("Profit trend")
                    profit_data = chart_data[
                        chart_data["Metric"].isin(
                            ["Gross Profit", "Operating Profit", "Net Income"]
                        )
                    ]

                    if not profit_data.empty:
                        profit_pivot = profit_data.pivot_table(
                            index="Year",
                            columns="Metric",
                            values="Value",
                            aggfunc="first"
                        )
                        st.line_chart(profit_pivot)
                    else:
                        st.info("Profit data was not extracted.")

        # Ratio analysis
        st.divider()
        st.header("Financial ratio analysis")

        if ratios:
            ratio_table = pd.DataFrame.from_dict(
                ratios, orient="index"
            )
            ratio_table.index.name = "Year"

            st.dataframe(
                ratio_table.style.format("{:.2f}", na_rep="—"),
                use_container_width=True
            )

            ratio_csv = ratio_table.to_csv().encode("utf-8")

            st.download_button(
                "Download financial ratios (CSV)",
                data=ratio_csv,
                file_name="financial_ratios.csv",
                mime="text/csv"
            )

        # Business insights
        st.divider()
        st.header("Automated business insights")

        insights = generate_insights(ratios)

        for insight in insights:
            st.markdown(f"- {insight}")

        st.caption(
            "These observations are generated using simple financial rules. "
            "They are not investment recommendations or a substitute "
            "for professional financial analysis."
        )

        # Evidence
        st.divider()
        st.header("Extracted evidence from the annual report")

        st.write(
            "Review the text evidence associated with each extracted "
            "financial metric."
        )

        for metric_name, metric_data in metrics.items():
            with st.expander(metric_name):
                evidence_records = metric_data.get("records", [])

                if not evidence_records:
                    st.write("No evidence records available.")
                else:
                    for record in evidence_records:
                        st.markdown(
                            f"**Year:** {record.get('year', 'Unknown')}"
                        )
                        st.markdown(
                            f"**Extracted value:** {record.get('value', 'Unknown')}"
                        )
                        st.markdown(
                            f"**Evidence:** {record.get('evidence', 'Not available')}"
                        )
                        st.markdown(
                            f"**Source line:** {record.get('source_line', 'Not available')}"
                        )
                        st.divider()

        with st.expander("View extracted report text"):
            st.text_area(
                "PDF text",
                report_text,
                height=400
            )

        st.success("Analysis completed.")

    except Exception as error:
        st.error("An error occurred while analysing this PDF.")
        st.exception(error)

