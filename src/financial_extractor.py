import re

FINANCIAL_METRICS = {
    "Revenue": ["revenue", "total revenue", "net sales", "sales revenue"],
    "Gross Profit": ["gross profit"],
    "Operating Profit": ["operating income", "operating profit", "income from operations"],
    "Net Income": ["net income", "net profit", "net earnings"],
    "Total Assets": ["total assets"],
    "Total Liabilities": ["total liabilities"],
    "Operating Cash Flow": [
        "operating cash flow",
        "net cash from operating activities",
        "cash flow from operating activities"
    ],
    "Total Debt": ["total debt"]
}

def extract_years(text):
    for line in text.splitlines():
        years = re.findall(r"(?<!\d)(20\d{2})(?!\d)", line)
        if len(years) >= 2:
            return list(dict.fromkeys(years))
    return []

def parse_number(value):
    value = value.strip().replace(",", "").replace("?", "").replace("$", "")
    negative = value.startswith("(") and value.endswith(")")
    value = value.strip("()")
    try:
        number = float(value)
        return -number if negative else number
    except ValueError:
        return None

def identify_metric(line):
    text = line.strip().lower()

    if re.match(r"^total liabilities\s+and\s+equity\b", text):
        return None

    for metric, aliases in FINANCIAL_METRICS.items():
        for alias in aliases:
            pattern = r"^" + re.escape(alias) + r"\b"
            match = re.match(pattern, text)
            if match:
                remainder = text[match.end():]
                if re.search(r"(?<!\w)\(?-?\d[\d,]*(?:\.\d+)?\)?", remainder):
                    return metric
    return None

def extract_financial_data(text):
    years = extract_years(text)
    results = {
        metric: {
            "matches_found": 0,
            "evidence": [],
            "records": []
        }
        for metric in FINANCIAL_METRICS
    }

    if not years:
        return {"years": [], "metrics": results}

    number_pattern = re.compile(
        r"(?<![\w.])\(?-?\d[\d,]*(?:\.\d+)?\)?(?![\w.])"
    )

    for line_number, line in enumerate(text.splitlines(), start=1):
        metric = identify_metric(line)
        if metric is None:
            continue

        # Remove the metric label before reading its numeric values.
        aliases = FINANCIAL_METRICS[metric]
        lower_line = line.strip().lower()
        remainder = lower_line

        for alias in sorted(aliases, key=len, reverse=True):
            match = re.match(r"^" + re.escape(alias) + r"\b", remainder)
            if match:
                remainder = remainder[match.end():]
                break

        tokens = number_pattern.findall(remainder)
        values = [parse_number(token) for token in tokens]
        values = [value for value in values if value is not None]

        if not values:
            continue

        evidence = line.strip()
        for year, value in zip(years, values):
            results[metric]["records"].append({
                "year": year,
                "value": value,
                "evidence": evidence,
                "source_line": line_number
            })

    # Remove duplicate metric/year/value combinations.
    for metric_data in results.values():
        unique = []
        seen = set()

        for record in metric_data["records"]:
            key = (record["year"], record["value"])
            if key not in seen:
                seen.add(key)
                unique.append(record)

        metric_data["records"] = unique
        metric_data["matches_found"] = len(unique)
        metric_data["evidence"] = [
            record["evidence"] for record in unique
        ]

    return {
        "years": years,
        "metrics": results
    }

def extract_financial_mentions(text):
    analysis = extract_financial_data(text)
    return {
        metric: data["evidence"]
        for metric, data in analysis["metrics"].items()
    }

def analyse_financial_report(text):
    return extract_financial_data(text)

def calculate_financial_ratios(metrics):
    def get_value(metric, year):
        records = metrics.get(metric, {}).get("records", [])
        matches = [
            record["value"]
            for record in records
            if record["year"] == year
        ]
        return matches[0] if matches else None

    years = set()
    for metric_data in metrics.values():
        for record in metric_data.get("records", []):
            years.add(str(record["year"]))

    years = sorted(years, reverse=True)
    ratios = {}

    for index, year in enumerate(years):
        revenue = get_value("Revenue", year)
        gross_profit = get_value("Gross Profit", year)
        operating_profit = get_value("Operating Profit", year)
        net_income = get_value("Net Income", year)
        total_assets = get_value("Total Assets", year)
        total_debt = get_value("Total Debt", year)

        current = {"Revenue": revenue}

        def percentage(numerator, denominator):
            if numerator is None or denominator in (None, 0):
                return None
            return numerator / denominator * 100

        current["Gross Profit Margin (%)"] = percentage(
            gross_profit, revenue
        )
        current["Operating Profit Margin (%)"] = percentage(
            operating_profit, revenue
        )
        current["Net Profit Margin (%)"] = percentage(
            net_income, revenue
        )
        current["Debt to Assets (%)"] = percentage(
            total_debt, total_assets
        )

        if index + 1 < len(years):
            previous_year = years[index + 1]
            previous_revenue = get_value("Revenue", previous_year)
            previous_income = get_value("Net Income", previous_year)

            current["Revenue Growth (%)"] = percentage(
                revenue - previous_revenue
                if revenue is not None and previous_revenue is not None
                else None,
                previous_revenue
            )

            current["Net Income Growth (%)"] = percentage(
                net_income - previous_income
                if net_income is not None and previous_income is not None
                else None,
                previous_income
            )
        else:
            current["Revenue Growth (%)"] = None
            current["Net Income Growth (%)"] = None

        ratios[year] = current

    return ratios
