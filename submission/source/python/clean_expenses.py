"""Validate, categorize, and clean expense transactions using the standard library."""
from __future__ import annotations
import argparse
import csv
from collections import Counter
from datetime import datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_DEFAULT = ROOT / "data" / "expenses_raw.csv"
CLEAN_DEFAULT = ROOT / "data" / "expenses_cleaned.csv"
REPORT_DEFAULT = ROOT / "reports" / "data_quality_report.md"
RAW_FIELDS = ["expense_id", "expense_date", "description", "amount", "transaction_type", "payment_method"]
CLEAN_FIELDS = RAW_FIELDS + ["category"]
CATEGORIES = ("Food", "Transport", "Shopping", "Utilities", "Health", "Entertainment", "Fitness", "Uncategorised")
RULES = {
    "Food": ("swiggy", "restaurant", "food delivery", "coffee", "big bazaar", "grocery"),
    "Transport": ("metro", "bus", "petrol", "cab"),
    "Utilities": ("electricity", "water bill", "internet"),
    "Shopping": ("amazon", "online shopping", "clothing", "book purchase", "notebook"),
    "Health": ("pharmacy", "medicine"),
    "Entertainment": ("movie",),
    "Fitness": ("gym",),
}

class DataValidationError(ValueError):
    """Raised when the input contains one or more invalid transactions."""

def categorize(description: str) -> str:
    text = description.casefold()
    for category, keywords in RULES.items():
        if any(keyword in text for keyword in keywords):
            return category
    return "Uncategorised"

def load_and_validate(path: Path) -> tuple[list[dict[str, str]], list[str]]:
    issues: list[str] = []
    rows: list[dict[str, str]] = []
    seen_ids: set[int] = set()
    if not path.is_file():
        raise FileNotFoundError(f"Input CSV was not found: {path}")
    with path.open(newline="", encoding="utf-8-sig") as source:
        reader = csv.DictReader(source)
        if reader.fieldnames != RAW_FIELDS:
            raise DataValidationError(f"Expected columns in this order: {', '.join(RAW_FIELDS)}; found: {reader.fieldnames}")
        for line_number, raw in enumerate(reader, start=2):
            row = {key: (raw.get(key) or "").strip() for key in RAW_FIELDS}
            problems: list[str] = []
            if raw.get(None):
                problems.append("row has more values than the header")
            if any(not value for value in row.values()):
                problems.append("missing required value")
            expense_id = row["expense_id"]
            numeric_id = None
            if expense_id:
                if not expense_id.isascii() or not expense_id.isdecimal():
                    problems.append("expense_id must be a positive whole number")
                else:
                    numeric_id = int(expense_id)
                    if numeric_id <= 0 or numeric_id > 9_999_999_999:
                        problems.append("expense_id must fit a positive Oracle NUMBER(10)")
                    if numeric_id in seen_ids:
                        problems.append(f"duplicate expense_id {expense_id}")
                    seen_ids.add(numeric_id)
            try:
                parsed_date = datetime.strptime(row["expense_date"], "%Y-%m-%d").date()
                if parsed_date.isoformat() != row["expense_date"]:
                    raise ValueError
            except ValueError:
                problems.append("invalid date (expected YYYY-MM-DD)")
            try:
                amount = Decimal(row["amount"])
                if not amount.is_finite() or amount <= 0:
                    problems.append("amount must be a positive number")
                elif amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP) <= 0:
                    problems.append("amount must remain positive after rounding to cents")
                elif amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP) > Decimal("99999999.99"):
                    problems.append("amount exceeds Oracle NUMBER(10,2)")
            except InvalidOperation:
                problems.append("amount is not numeric")
            if len(row["description"]) > 150:
                problems.append("description exceeds Oracle VARCHAR2(150)")
            if row["transaction_type"] not in ("EXPENSE", "REFUND"):
                problems.append("transaction_type must be EXPENSE or REFUND")
            if row["payment_method"] not in ("UPI", "CARD", "CASH"):
                problems.append("payment_method must be UPI, CARD, or CASH")
            if problems:
                issues.append(f"CSV row {line_number}: " + "; ".join(problems))
                continue
            row["expense_date"] = parsed_date.isoformat()
            row["amount"] = str(amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
            rows.append(row)
    if issues:
        raise DataValidationError("Input validation failed:\n" + "\n".join(issues))
    if not rows:
        raise DataValidationError("Input CSV contains no transactions")
    return rows, issues

def write_quality_report(path: Path, rows: list[dict[str, str]], raw_count: int) -> None:
    ids = [row["expense_id"] for row in rows]
    cats = Counter(categorize(row["description"]) for row in rows)
    refunds = sum(1 for row in rows if row["transaction_type"] == "REFUND")
    lines = ["# Data quality report", "", "## Validation result", "", "**PASS** — input file passed required-column, missing-value, duplicate-ID, date, amount, transaction-type, and payment-method checks.", "", f"- Source rows: {raw_count}", f"- Valid rows written: {len(rows)}", f"- Missing required values: 0", f"- Duplicate IDs: {len(ids) - len(set(ids))}", f"- Refund rows preserved: {refunds}", f"- Uncategorised rows: {cats.get('Uncategorised', 0)}", "", "## Category counts", "", "| Category | Rows |", "|---|---:|"]
    lines.extend(f"| {category} | {cats.get(category, 0)} |" for category in CATEGORIES)
    lines += ["", "## Notes", "", "Rules are keyword-based and run in the order defined in `python/clean_expenses.py`. Unmatched descriptions remain `Uncategorised`; no transaction rows are silently dropped. The program stops with a row-level error list when any input row is invalid.", ""]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")

def clean_file(input_path: Path = RAW_DEFAULT, output_path: Path = CLEAN_DEFAULT, report_path: Path = REPORT_DEFAULT) -> list[dict[str, str]]:
    rows, _ = load_and_validate(input_path)
    for row in rows:
        row["category"] = categorize(row["description"])
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=CLEAN_FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    write_quality_report(report_path, rows, len(rows))
    print(f"Validated and cleaned {len(rows)} transactions.")
    print(f"Cleaned CSV: {output_path}")
    print(f"Quality report: {report_path}")
    return rows

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=RAW_DEFAULT, help="Raw CSV path")
    parser.add_argument("--output", type=Path, default=CLEAN_DEFAULT, help="Cleaned CSV path")
    parser.add_argument("--report", type=Path, default=REPORT_DEFAULT, help="Quality report path")
    args = parser.parse_args()
    try:
        clean_file(args.input, args.output, args.report)
    except (OSError, DataValidationError) as exc:
        parser.error(str(exc))

if __name__ == "__main__":
    main()
