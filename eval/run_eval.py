import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.financial_extractor import extract_financial_data

SAMPLE_REPORT = """
2025 2024 2023
Revenue 1250.0 1080.0 920.0
Gross profit 812.5 680.4 561.2
Operating income 300.0 220.0 155.0
Net income 207.0 150.0 102.75
Total assets 900.0 785.0 680.0
Total liabilities 450.0 435.0 425.0
"""

EXPECTED = {
    "Revenue": 1250.0,
    "Gross Profit": 812.5,
    "Operating Profit": 300.0,
    "Net Income": 207.0,
    "Total Assets": 900.0,
    "Total Liabilities": 450.0,
}


def main():
    result = extract_financial_data(SAMPLE_REPORT)
    metrics = result["metrics"]

    passed = 0
    print("\nANNUAL REPORT EXTRACTOR EVALUATION")
    print("-" * 45)

    for metric, expected in EXPECTED.items():
        records = metrics.get(metric, {}).get("records", [])
        actual = records[0]["value"] if records else None
        success = actual == expected

        if success:
            passed += 1

        print(
            f"{metric}: Expected={expected}, "
            f"Actual={actual}, "
            f"{'PASS' if success else 'FAIL'}"
        )

    accuracy = passed / len(EXPECTED) * 100

    print("-" * 45)
    print(f"Evaluation accuracy: {accuracy:.1f}%")
    print(f"Passed: {passed}/{len(EXPECTED)}")


if __name__ == "__main__":
    main()
