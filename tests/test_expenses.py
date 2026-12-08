"""Unit tests for validation, categorisation, and financial calculations."""
import csv
import sys
import tempfile
import unittest
from pathlib import Path
from decimal import Decimal
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
from clean_expenses import RAW_FIELDS, DataValidationError, categorize, load_and_validate
from expense_analysis import analyze, compare_monthly_budget

class ExpenseWorkflowTests(unittest.TestCase):
    def write_csv(self, directory, rows, fields=RAW_FIELDS):
        path = Path(directory) / "test.csv"
        with path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fields); writer.writeheader(); writer.writerows(rows)
        return path
    def sample(self, **updates):
        row = dict(expense_id="1", expense_date="2026-01-31", description="Coffee shop", amount="10.25", transaction_type="EXPENSE", payment_method="CARD"); row.update(updates); return row
    def test_category_rules_and_unknown(self):
        self.assertEqual(categorize("Metro card"), "Transport")
        self.assertEqual(categorize("Unknown local purchase"), "Uncategorised")
    def test_valid_input_and_iso_date(self):
        with tempfile.TemporaryDirectory() as tmp:
            rows, _ = load_and_validate(self.write_csv(tmp, [self.sample()])); self.assertEqual(rows[0]["expense_date"], "2026-01-31"); self.assertEqual(rows[0]["amount"], "10.25")
    def test_missing_value_rejected(self): self.assert_invalid(amount="")
    def test_duplicate_ids_rejected(self):
        with tempfile.TemporaryDirectory() as tmp: self.assertRaises(DataValidationError, load_and_validate, self.write_csv(tmp, [self.sample(), self.sample(expense_date="2026-02-01")]))
    def test_numeric_duplicate_ids_rejected(self):
        with tempfile.TemporaryDirectory() as tmp: self.assertRaises(DataValidationError, load_and_validate, self.write_csv(tmp, [self.sample(expense_id="1"), self.sample(expense_id="01", expense_date="2026-02-01")]))
    def test_non_numeric_id_rejected(self): self.assert_invalid(expense_id="A1")
    def test_invalid_date_rejected(self): self.assert_invalid(expense_date="31/01/2026")
    def test_non_numeric_amount_rejected(self): self.assert_invalid(amount="abc")
    def test_zero_amount_rejected(self): self.assert_invalid(amount="0")
    def test_amount_rounding_to_zero_rejected(self): self.assert_invalid(amount="0.001")
    def assert_invalid(self, **updates):
        with tempfile.TemporaryDirectory() as tmp: self.assertRaises(DataValidationError, load_and_validate, self.write_csv(tmp, [self.sample(**updates)]))
    def test_refunds_and_month_end_calculation(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"clean.csv"
            with path.open("w",newline="") as f:
                w=csv.DictWriter(f,fieldnames=["expense_date","amount","transaction_type","payment_method","category"]); w.writeheader(); w.writerows([dict(expense_date="2026-01-31",amount="100.00",transaction_type="EXPENSE",payment_method="UPI",category="Food"),dict(expense_date="2026-01-31",amount="20.00",transaction_type="REFUND",payment_method="UPI",category="Food"),dict(expense_date="2026-02-28",amount="50.00",transaction_type="EXPENSE",payment_method="CARD",category="Transport"),dict(expense_date="2026-03-31",amount="30.00",transaction_type="EXPENSE",payment_method="CASH",category="Shopping")])
            result=analyze(path); self.assertEqual(result["count"],4); self.assertEqual(result["net"],Decimal("160.00")); self.assertEqual(result["monthly"]["2026-01"]["refunds"],Decimal("20.00")); self.assertEqual(set(result["monthly"]),{"2026-01","2026-02","2026-03"})
    def test_budget_breach_and_within_budget(self):
        monthly={"2026-01":{"expenses":Decimal("120"),"refunds":Decimal("20")},"2026-02":{"expenses":Decimal("75"),"refunds":Decimal("0")}}
        result=compare_monthly_budget(monthly,{"2026-01":Decimal("90"),"2026-02":Decimal("100")})
        self.assertEqual(result["2026-01"]["status"],"BREACH")
        self.assertEqual(result["2026-02"]["status"],"WITHIN BUDGET")
    def test_real_dataset_reconciles(self):
        path=ROOT/"data"/"expenses_cleaned.csv"; result=analyze(path); self.assertEqual(result["count"],30); self.assertEqual(result["expenses"],Decimal("20963.00")); self.assertEqual(result["refunds"],Decimal("400.00")); self.assertEqual(result["net"],Decimal("20563.00"))

if __name__ == "__main__": unittest.main()
