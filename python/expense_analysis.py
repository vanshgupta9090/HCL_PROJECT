"""Create reproducible monthly and category expense summaries from cleaned CSV."""
from __future__ import annotations
import argparse
import csv
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
from clean_expenses import CLEAN_DEFAULT
ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DEFAULT = ROOT / "reports" / "insights_summary.md"
BUDGETS = {"2026-01": Decimal("5000.00"), "2026-02": Decimal("6000.00"), "2026-03": Decimal("5500.00")}

def compare_monthly_budget(monthly: dict, budgets: dict = BUDGETS) -> dict:
    """Return net actual, variance, and status for each configured month."""
    comparison = {}
    for month, budget in budgets.items():
        values = monthly.get(month, {"expenses": Decimal("0"), "refunds": Decimal("0")})
        net = values["expenses"] - values["refunds"]
        comparison[month] = {"budget": budget, "net": net, "variance": budget - net,
                             "status": "BREACH" if net > budget else "WITHIN BUDGET"}
    return comparison

def analyze(path: Path) -> dict:
    monthly = defaultdict(lambda: {"expenses": Decimal("0"), "refunds": Decimal("0")})
    category = defaultdict(lambda: {"expenses": Decimal("0"), "refunds": Decimal("0")})
    payments = defaultdict(lambda: {"expenses": Decimal("0"), "refunds": Decimal("0"), "count": 0})
    total_expenses = Decimal("0"); total_refunds = Decimal("0"); count = 0
    with path.open(newline="", encoding="utf-8-sig") as source:
        reader = csv.DictReader(source)
        required = {"expense_date", "amount", "transaction_type", "payment_method", "category"}
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise ValueError(f"Cleaned CSV must include: {', '.join(sorted(required))}")
        for row in reader:
            month = row["expense_date"][:7]; amount = Decimal(row["amount"]); kind = row["transaction_type"]
            count += 1; payments[row["payment_method"]]["count"] += 1
            if kind == "EXPENSE":
                total_expenses += amount; monthly[month]["expenses"] += amount; category[row["category"]]["expenses"] += amount; payments[row["payment_method"]]["expenses"] += amount
            elif kind == "REFUND":
                total_refunds += amount; monthly[month]["refunds"] += amount; category[row["category"]]["refunds"] += amount; payments[row["payment_method"]]["refunds"] += amount
            else:
                raise ValueError(f"Unknown transaction_type: {kind}")
    return {"count": count, "expenses": total_expenses, "refunds": total_refunds, "net": total_expenses-total_refunds, "monthly": dict(monthly), "category": dict(category), "payments": dict(payments)}

def make_report(result: dict, output: Path) -> None:
    money = lambda x: f"₹{x:,.2f}"
    lines = ["# Expense analysis and findings", "", "## Dataset totals", "", f"- Transactions: {result['count']}", f"- Gross expenses: {money(result['expenses'])}", f"- Refunds: {money(result['refunds'])}", f"- Net spending: {money(result['net'])}", "", "## Monthly spending", "", "| Month | Expenses | Refunds | Net spending |", "|---|---:|---:|---:|"]
    for month, vals in sorted(result["monthly"].items()): lines.append(f"| {month} | {money(vals['expenses'])} | {money(vals['refunds'])} | {money(vals['expenses']-vals['refunds'])} |")
    lines += ["", "## Category analysis", "", "| Category | Expenses | Refunds | Net |", "|---|---:|---:|---:|"]
    for cat, vals in sorted(result["category"].items(), key=lambda p: p[1]["expenses"], reverse=True): lines.append(f"| {cat} | {money(vals['expenses'])} | {money(vals['refunds'])} | {money(vals['expenses']-vals['refunds'])} |")
    lines += ["", "## Payment method", "", "| Method | Transactions | Expenses | Refunds | Net |", "|---|---:|---:|---:|---:|"]
    for method, vals in sorted(result["payments"].items()): lines.append(f"| {method} | {vals['count']} | {money(vals['expenses'])} | {money(vals['refunds'])} | {money(vals['expenses']-vals['refunds'])} |")
    lines += ["", "## Budget comparison", "", "| Month | Budget | Net spending | Remaining / (over) | Status |", "|---|---:|---:|---:|---|"]
    for month, values in sorted(compare_monthly_budget(result["monthly"]).items()):
        lines.append(f"| {month} | {money(values['budget'])} | {money(values['net'])} | {money(values['variance'])} | {values['status']} |")
    lines += ["", "## Findings", ""]
    top_month = max(result["monthly"], key=lambda m: result["monthly"][m]["expenses"]-result["monthly"][m]["refunds"])
    top_cat = max(result["category"], key=lambda c: result["category"][c]["expenses"]-result["category"][c]["refunds"])
    lines += [f"- Highest net-spend month: **{top_month}** ({money(result['monthly'][top_month]['expenses']-result['monthly'][top_month]['refunds'])}).", f"- Highest net-spend category: **{top_cat}** ({money(result['category'][top_cat]['expenses']-result['category'][top_cat]['refunds'])}).", "- This is a small, synthetic sample. It supports a project demonstration and should not be treated as a representation of real customer activity.", ""]
    output.parent.mkdir(parents=True, exist_ok=True); output.write_text("\n".join(lines), encoding="utf-8")

def main():
    parser=argparse.ArgumentParser(description=__doc__); parser.add_argument("--input",type=Path,default=CLEAN_DEFAULT); parser.add_argument("--output",type=Path,default=OUTPUT_DEFAULT); args=parser.parse_args()
    result=analyze(args.input); make_report(result,args.output); print(f"Analyzed {result['count']} transactions; report: {args.output}")
if __name__ == "__main__": main()
