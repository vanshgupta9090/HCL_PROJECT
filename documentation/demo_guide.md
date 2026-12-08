# Project demonstration guide

A 5–7 minute walkthrough for an academic presentation. Keep the synthetic-data note visible and do not imply that the sample represents real bank customers.

## 1. Introduce the problem (30–45 seconds)

Explain that the project demonstrates cleaning transaction records, subtracting refunds, grouping transactions, and checking monthly budgets using a small synthetic CSV.

## 2. Show the input and validation workflow (1–2 minutes)

Open `data/expenses_raw.csv` and point out the six source columns, positive amounts, refund rows, and month-end dates. From the project root, run:

```bash
python3 python/clean_expenses.py
```

Show `data/expenses_cleaned.csv` and `reports/data_quality_report.md`. Explain that the script stops if required data is invalid instead of silently dropping rows. Demonstrate an unknown description with `Uncategorised`.

## 3. Explain the analysis (1 minute)

Run:

```bash
python3 python/expense_analysis.py
```

Show `reports/insights_summary.md`. For the included sample: 30 rows; gross expenses INR 20,963; refunds INR 400; net INR 20,563. January, February, and March each exceed their example monthly budget after refunds.

## 4. Explain database implementation (1–2 minutes)

In Oracle SQL Developer, show `sql/create_tables.sql`, import the cleaned CSV with `YYYY-MM-DD` date format, seed budgets, and run `sql/expense_queries.sql`. Show the transaction count and total reconciliation. Then compile and run `sql/budget_procedure.sql` with DBMS Output enabled. This live demonstration is pending until run against an Oracle schema.

## 5. Explain the dashboard (1–2 minutes)

Open the saved Power BI report linked in `powerbi/dashboard_status.md` while signed into the same account. Present the four KPI cards, category donut, monthly trend, budget-versus-actual chart, slicers, and transaction detail table. A local PBIX and screenshots were not confirmed; retry export only if the submission requires them.

## 6. Close with evidence and limits (30 seconds)

Show `reports/testing_report.md`: the Python tests passed and the Power BI Web report was saved and checked; Oracle execution remains pending. Mention that keyword categories may need human review and that this project is a demonstration, not a live financial product.
