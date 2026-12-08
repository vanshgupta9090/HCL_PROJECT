# Project execution guide

## Python

From the project root, run:

```bash
python3 python/clean_expenses.py
python3 python/expense_analysis.py
python3 -m unittest discover -s tests -v
```

The cleaner uses only Python standard-library packages and writes `data/expenses_cleaned.csv` plus `reports/data_quality_report.md`. The analysis writes `reports/insights_summary.md`. The expected dataset results are 30 transactions, INR 20,963 gross expenses, INR 400 refunds, and INR 20,563 net spending.

## Oracle SQL and PL/SQL

In Oracle SQL Developer, connect to a dedicated schema and run `sql/create_tables.sql` once. Import `data/expenses_cleaned.csv` into `EXPENSES`; map columns by name and set `expense_date` to `YYYY-MM-DD`. Then run `sql/insert_budget.sql`, `sql/expense_queries.sql`, and `sql/budget_procedure.sql` in that order. Enable DBMS Output. The schema scripts are Oracle-specific and were not executed against a live database in this environment.

## Power BI Web

The saved web report is `Personal Expense Tracker Dashboard` in My workspace. Open the link in `powerbi/dashboard_status.md` while signed into the same account to view it. The semantic model contains both CSVs, verified measures, the month relationship, and the requested visuals. A local PBIX export was attempted but no file was verified in the project or Downloads. If a PBIX is required, retry **File → Download this file** in the Power BI service and verify the result in Power BI Desktop. No screenshots or PDF export were saved locally.

## Final PDF

The finished report is `HCLTech_Personal_Expense_Tracker_Project_Report.pdf`. To regenerate it using the bundled runtime in this environment, run:

```bash
/Users/vanshgupta/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3 submission/generate_report.py
```

The generator uses ReportLab; it is separate from the standard-library data workflow.
