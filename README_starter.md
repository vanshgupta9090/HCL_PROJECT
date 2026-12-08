# HCLTech Project 9 – Personal Expense Tracker and Budget Dashboard

## Objective
Categorise personal expenses, store transactions in Oracle, check monthly budgets using PL/SQL, and build a Power BI dashboard.

## Files
- `expenses_raw.csv` – small self-generated sample dataset (30 transactions).
- `clean_expenses.py` – categorises descriptions and creates the cleaned CSV.
- `oracle_project9.sql` – Oracle tables, view, queries and PL/SQL budget-check procedure.
- `expenses_cleaned.csv` – generated after running the Python script.

## Step 1: Run Python
Open this folder in VS Code and run:

```bash
python3 clean_expenses.py
```

This uses Python's standard library; no pip installation is required.

## Step 2: Oracle SQL
1. Open Oracle SQL Developer and connect to your schema.
2. Run the `CREATE TABLE expenses` statement from `oracle_project9.sql`.
3. Import `expenses_cleaned.csv` into the `EXPENSES` table using SQL Developer's table import wizard.
4. Map the CSV columns to the table columns. For `expense_date`, use the format `YYYY-MM-DD` if prompted.
5. Run the remaining statements in `oracle_project9.sql`.
6. Enable DBMS Output and run the procedure test block.

Note: Run the table creation and data import only once. If you need a clean rerun, drop the view, procedure and tables first, then recreate them.

## Step 3: Power BI
1. Import `expenses_cleaned.csv` using Get Data > Text/CSV.
2. Set `expense_date` to Date and `amount` to Decimal Number.
3. Create a calculated column:
   `Net Amount = IF(expenses_cleaned[transaction_type] = "REFUND", -expenses_cleaned[amount], expenses_cleaned[amount])`
4. Create measures:
   `Total Spending = SUM(expenses_cleaned[Net Amount])`
   `Transaction Count = COUNT(expenses_cleaned[expense_id])`
5. Add visuals:
   - Card: Total Spending
   - Pie chart: category by Net Amount
   - Line chart: expense_date by Net Amount (use Month on the X-axis)
   - Slicer: category
   - Slicer: payment_method
   - Table: date, description, category, transaction_type, amount
6. Save as `Personal_Expense_Tracker.pbix`.

## Test cases
- Uncategorised expense: `Unknown local purchase` should be marked `Uncategorised`.
- Refund: refunds must reduce net spending.
- Month-end dates: include 2026-01-31, 2026-02-28 and 2026-03-31 in the correct month.
- Budget breach: compare each monthly net spend with its configured budget.
- Reconciliation: transaction count and monthly net totals in Oracle should match the CSV.

## KPI definitions
- Gross expenses: sum of rows where transaction_type = EXPENSE.
- Refunds: sum of rows where transaction_type = REFUND.
- Net spending: gross expenses minus refunds.
- Budget variance: monthly budget minus net spending.
- Budget breach: net spending greater than monthly budget.

## Important
This is a self-generated sample dataset for demonstrating the project workflow. In your final submission, label it clearly as sample/synthetic data and do not claim it represents real customer transactions.
