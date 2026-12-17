import re

FINANCIAL_METRICS = {
    "Revenue": ["turnover", "revenue", "total revenue", "net sales", "sales revenue"],
    "Gross Profit": ["gross profit"],
    "Operating Profit": ["operating profit", "operating income", "income from operations"],
    "Net Income": ["total net profit", "net income", "net profit", "net earnings"],
    "Total Assets": ["total assets"],
    "Total Liabilities": ["total liabilities"],
    "Operating Cash Flow": [
        "cash flow from operating activities",
        "net cash from operating activities",
        "operating cash flow"
    ],
    "Total Debt": ["total debt"]
}

STATEMENT_HEADINGS = [
    "consolidated income statement",
    "consolidated statement of comprehensive income",
    "consolidated balance sheet",
    "consolidated statement of changes in equity",
    "consolidated cash flow statement",
    "consolidated statement of cash flows"
]

NUMBER_PATTERN = re.compile(
    r"(?<![\w.])\(?-?\d[\d,]*(?:\.\d+)?\)?(?![\w.])"
)


def parse_number(value):
    value = value.strip().replace(",", "").replace("€", "")
    value = value.replace("$", "").replace("£", "")

    negative = value.startswith("(") and value.endswith(")")
    value = value.strip("()")

    try:
        number = float(value)
        return -number if negative else number
    except ValueError:
        return None


def extract_years(text):
    years = re.findall(r"(?<!\d)20\d{2}(?!\d)", text)
    return list(dict.fromkeys(years))


def get_statement_blocks(lines):
    blocks = []

    for index, line in enumerate(lines):
        lower = line.strip().lower()

        for heading in STATEMENT_HEADINGS:
            if lower == heading:
                blocks.append({
                    "heading": heading,
                    "start": index
                })
                break

    for position, block in enumerate(blocks):
        next_start = (
            blocks[position + 1]["start"]
            if position + 1 < len(blocks)
            else len(lines)
        )

        block["lines"] = lines[block["start"]:next_start]

    return blocks


def extract_header_years(lines):
    header = []

    for line in lines[1:35]:
        if any(
            re.match(r"^\s*" + re.escape(alias) + r"\b", line.strip(), re.I)
            for aliases in FINANCIAL_METRICS.values()
            for alias in aliases
        ):
            break

        header.append(line)

    return extract_years("\n".join(header))


def match_metric(line):
    text = line.strip().lower()

    if not text:
        return None

    if re.match(r"^total liabilities\s+and\b", text):
        return None

    if re.match(r"^total assets\s+increase", text):
        return None

    for metric, aliases in FINANCIAL_METRICS.items():
        for alias in sorted(aliases, key=len, reverse=True):
            if re.match(r"^" + re.escape(alias) + r"\b", text):
                return metric

    return None


def extract_row_values(line, metric):
    aliases = FINANCIAL_METRICS[metric]
    remainder = line.strip()

    for alias in sorted(aliases, key=len, reverse=True):
        match = re.match(
            r"^" + re.escape(alias) + r"\b",
            remainder,
            re.I
        )

        if match:
            remainder = remainder[match.end():]
            break

    tokens = NUMBER_PATTERN.findall(remainder)

    # Remove a leading financial statement note reference.
    # Example: Turnover 2 50,503 52,479 51,680
    if len(tokens) > 1:
        first = tokens[0]

        if re.fullmatch(r"\d{1,2}[A-Za-z]?", first):
            tokens = tokens[1:]

    return [
        parse_number(token)
        for token in tokens
        if parse_number(token) is not None
    ]


def extract_financial_data(text):
    lines = text.splitlines()

    results = {
        metric: {
            "matches_found": 0,
            "evidence": [],
            "records": []
        }
        for metric in FINANCIAL_METRICS
    }

    blocks = get_statement_blocks(lines)

    # Support simple financial tables without statement headings.
    if not blocks:
        years = []
        for line in lines:
            found = extract_years(line)
            if len(found) >= 2:
                years = found
                break

        if years:
            for line_number, line in enumerate(lines, start=1):
                metric = match_metric(line)
                if metric is None:
                    continue

                values = extract_row_values(line, metric)
                if len(values) != len(years):
                    continue

                for year, value in zip(years, values):
                    results[metric]["records"].append({
                        "year": year,
                        "value": value,
                        "evidence": line.strip(),
                        "source_line": line_number
                    })

            for metric_data in results.values():
                metric_data["matches_found"] = len(metric_data["records"])
                metric_data["evidence"] = [
                    record["evidence"] for record in metric_data["records"]
                ]

            return {"years": years, "metrics": results}

    # Prioritise the actual consolidated financial statements.
    preferred_headings = [
        "consolidated income statement",
        "consolidated balance sheet",
        "consolidated cash flow statement",
        "consolidated statement of cash flows"
    ]

    selected = {}

    for heading in preferred_headings:
        matching = [
            block for block in blocks
            if block["heading"] == heading
        ]

        if matching:
            selected[heading] = matching[-1]

    # Map metrics to their relevant financial statement.
    metric_statement = {
        "Revenue": ["consolidated income statement"],
        "Gross Profit": ["consolidated income statement"],
        "Operating Profit": ["consolidated income statement"],
        "Net Income": ["consolidated income statement"],
        "Total Assets": ["consolidated balance sheet"],
        "Total Liabilities": ["consolidated balance sheet"],
        "Operating Cash Flow": [
            "consolidated cash flow statement",
            "consolidated statement of cash flows"
        ],
        "Total Debt": ["consolidated balance sheet"]
    }

    all_years = []

    for metric, headings in metric_statement.items():
        for heading in headings:
            block = selected.get(heading)

            if not block:
                continue

            statement_lines = block["lines"]
            years = extract_header_years(statement_lines)

            if not years:
                continue

            all_years.extend(years)

            candidates = []

            for offset, line in enumerate(statement_lines):
                matched_metric = match_metric(line)

                if matched_metric != metric:
                    continue

                values = extract_row_values(line, metric)

                if not values:
                    continue

                # Do not associate a row with years if the
                # number of values does not match its header.
                if len(values) != len(years):
                    continue

                candidates.append({
                    "values": values,
                    "evidence": line.strip(),
                    "source_line": block["start"] + offset + 1
                })

            if not candidates:
                continue

            # Prefer the most specific net income measure.
            if metric == "Net Income":
                preferred = [
                    candidate for candidate in candidates
                    if candidate["evidence"].lower().startswith("total net profit")
                ]

                if preferred:
                    candidates = preferred

            # Use the first matching row in the relevant statement.
            chosen = candidates[0]

            for year, value in zip(years, chosen["values"]):
                results[metric]["records"].append({
                    "year": year,
                    "value": value,
                    "evidence": chosen["evidence"],
                    "source_line": chosen["source_line"]
                })

    # Fallback: locate operating cash flow in financial disclosures.
    if not results["Operating Cash Flow"]["records"]:
        cash_candidates = []

        for index, line in enumerate(lines):
            if not re.match(
                r"^cash flow from operating activities\b",
                line.strip(),
                re.I
            ):
                continue

            values = extract_row_values(line, "Operating Cash Flow")
            if not values:
                continue

            nearby_header = " ".join(lines[max(0, index - 8):index])
            years = extract_years(nearby_header)

            if len(years) != len(values):
                continue

            is_detailed = "? million" in nearby_header.lower()

            cash_candidates.append({
                "years": years,
                "values": values,
                "evidence": line.strip(),
                "source_line": index + 1,
                "is_detailed": is_detailed
            })

        if cash_candidates:
            chosen = max(
                cash_candidates,
                key=lambda item: (len(item["years"]), item["is_detailed"])
            )

            for year, value in zip(chosen["years"], chosen["values"]):
                results["Operating Cash Flow"]["records"].append({
                    "year": year,
                    "value": value,
                    "evidence": chosen["evidence"],
                    "source_line": chosen["source_line"]
                })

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

    years = sorted(set(all_years), reverse=True)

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

        for record in records:
            if str(record["year"]) == str(year):
                return record["value"]

        return None

    years = set()

    for metric_data in metrics.values():
        for record in metric_data.get("records", []):
            years.add(str(record["year"]))

    years = sorted(years, reverse=True)
    ratios = {}

    def percentage(numerator, denominator):
        if numerator is None or denominator in (None, 0):
            return None

        return numerator / denominator * 100

    for index, year in enumerate(years):
        revenue = get_value("Revenue", year)
        gross_profit = get_value("Gross Profit", year)
        operating_profit = get_value("Operating Profit", year)
        net_income = get_value("Net Income", year)
        total_assets = get_value("Total Assets", year)
        total_debt = get_value("Total Debt", year)

        current = {
            "Revenue": revenue,
            "Gross Profit Margin (%)": percentage(gross_profit, revenue),
            "Operating Profit Margin (%)": percentage(operating_profit, revenue),
            "Net Profit Margin (%)": percentage(net_income, revenue),
            "Debt to Assets (%)": percentage(total_debt, total_assets)
        }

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


# ---------------------------------------------------------
# Improved PDF extraction support
# ---------------------------------------------------------

def get_statement_blocks(lines):
    blocks = []

    for index, line in enumerate(lines):
        heading = re.sub(r"^\s*\d+[\.\)]\s*", "", line.strip())
        heading = heading.rstrip(":").strip().lower()

        if heading in STATEMENT_HEADINGS:
            blocks.append({
                "heading": heading,
                "start": index
            })

    for position, block in enumerate(blocks):
        next_start = (
            blocks[position + 1]["start"]
            if position + 1 < len(blocks)
            else len(lines)
        )
        block["lines"] = lines[block["start"]:next_start]

    return blocks


def extract_header_years(lines):
    header = []

    for line in lines[1:40]:
        if match_metric(line):
            break
        header.append(line)

    return extract_years("\n".join(header))


def _collect_metric_values(lines, index, metric, expected_count=None):
    values = extract_row_values(lines[index], metric)

    if values:
        return values[:expected_count] if expected_count else values

    collected = []

    for line in lines[index + 1:index + 8]:
        stripped = line.strip()

        if not stripped:
            continue

        if match_metric(stripped):
            break

        if not re.fullmatch(
            r"\(?-?\d[\d,]*(?:\.\d+)?\)?",
            stripped
        ):
            break

        number = parse_number(stripped)

        if number is not None:
            collected.append(number)

        if expected_count and len(collected) == expected_count:
            break

    return collected


def extract_financial_data(text):
    lines = text.splitlines()

    results = {
        metric: {
            "matches_found": 0,
            "evidence": [],
            "records": []
        }
        for metric in FINANCIAL_METRICS
    }

    blocks = get_statement_blocks(lines)

    metric_statement = {
        "Revenue": ["consolidated income statement"],
        "Gross Profit": ["consolidated income statement"],
        "Operating Profit": ["consolidated income statement"],
        "Net Income": ["consolidated income statement"],
        "Total Assets": ["consolidated balance sheet"],
        "Total Liabilities": ["consolidated balance sheet"],
        "Operating Cash Flow": [
            "consolidated cash flow statement",
            "consolidated statement of cash flows"
        ],
        "Total Debt": ["consolidated balance sheet"]
    }

    all_years = []

    for metric, headings in metric_statement.items():
        for heading in headings:
            matching_blocks = [
                block for block in blocks
                if block["heading"] == heading
            ]

            if not matching_blocks:
                continue

            block = matching_blocks[-1]
            statement_lines = block["lines"]
            years = extract_header_years(statement_lines)

            if not years:
                continue

            all_years.extend(years)

            candidates = []

            for offset, line in enumerate(statement_lines):
                if match_metric(line) != metric:
                    continue

                values = _collect_metric_values(
                    statement_lines, offset, metric, len(years)
                )

                if len(values) != len(years):
                    continue

                candidates.append({
                    "values": values,
                    "evidence": line.strip(),
                    "source_line": block["start"] + offset + 1
                })

            if not candidates:
                continue

            if metric == "Net Income":
                preferred = [
                    item for item in candidates
                    if item["evidence"].lower().startswith(
                        "total net profit"
                    )
                ]

                if preferred:
                    candidates = preferred

            chosen = candidates[0]

            for year, value in zip(years, chosen["values"]):
                results[metric]["records"].append({
                    "year": year,
                    "value": value,
                    "evidence": chosen["evidence"],
                    "source_line": chosen["source_line"]
                })

            break

    # Fallback for simple financial tables without statement headings.
    if not any(item["records"] for item in results.values()):
        for metric in ["Revenue", "Gross Profit", "Operating Profit",
                       "Net Income", "Total Assets", "Total Liabilities",
                       "Operating Cash Flow", "Total Debt"]:
            for index, line in enumerate(lines):
                if match_metric(line) != metric:
                    continue

                values = _collect_metric_values(lines, index, metric)
                if not values:
                    continue

                nearby = "\\n".join(lines[max(0, index - 10):index])
                years = extract_years(nearby)

                if len(years) < len(values):
                    for header_index in range(index - 1, max(-1, index - 15), -1):
                        possible_years = extract_years(lines[header_index])
                        if len(possible_years) >= len(values):
                            years = possible_years
                            break

                if len(years) < len(values):
                    continue

                for year, value in zip(years[:len(values)], values):
                    results[metric]["records"].append({
                        "year": year,
                        "value": value,
                        "evidence": line.strip(),
                        "source_line": index + 1
                    })
                break

    # Find operating cash flow and total debt in other
    # financial disclosures when absent from statements.

    for metric in ["Operating Cash Flow", "Total Debt"]:
        if results[metric]["records"]:
            continue

        candidates = []

        for index, line in enumerate(lines):
            if match_metric(line) != metric:
                continue

            values = _collect_metric_values(
                lines, index, metric
            )

            if not values:
                continue

            nearby = "\n".join(lines[max(0, index - 60):index])
            years = sorted(set(extract_years(nearby)), reverse=True)

            if len(years) < len(values):
                years = sorted(set(all_years), reverse=True)

            if len(years) < len(values):
                continue

            years = years[:len(values)]

            candidates.append({
                "years": years,
                "values": values,
                "evidence": line.strip(),
                "source_line": index + 1
            })

        if candidates:
            chosen = max(
                candidates,
                key=lambda item: len(item["values"])
            )

            for year, value in zip(
                chosen["years"], chosen["values"]
            ):
                results[metric]["records"].append({
                    "year": year,
                    "value": value,
                    "evidence": chosen["evidence"],
                    "source_line": chosen["source_line"]
                })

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

    years = sorted(
        {
            str(record["year"])
            for metric_data in results.values()
            for record in metric_data["records"]
        },
        reverse=True
    )

    return {
        "years": years,
        "metrics": results
    }

