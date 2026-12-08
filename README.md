# Personal Expense Tracker and Budget Dashboard

A beginner-friendly academic project showing a complete sample data workflow with Python, Oracle SQL/PLSQL, and a saved Power BI Web dashboard. The included transactions are synthetic sample data and do not represent real customers.

## Features

- Validates CSV columns, missing values, duplicate IDs, dates, positive amounts, transaction types, and payment methods.
- Categorizes descriptions and preserves unknown descriptions for review.
- Calculates gross expenses, refunds, net spending, monthly/category/payment summaries.
- Provides Oracle tables, queries, example budgets, and a refund-aware PL/SQL budget procedure.
- Includes a saved Power BI Web report, DAX measures, data model notes, tests, reports, and academic documentation.

## Project structure

```text
HCLTech_Project_9/
├── data/                 # Raw, cleaned, and monthly budget CSV plus data dictionary
├── python/               # Cleaner, analysis, standard-library requirements
├── sql/                  # Oracle table, budget, query, and procedure scripts
├── powerbi/               # DAX and dashboard/model instructions
├── reports/               # Generated data quality and analysis reports
├── documentation/        # Project write-up, methodology, ER, KPI definitions
├── screenshots/           # Reserved for genuine screenshots
├── tests/                 # Python unittest suite
└── README.md
```

Original starter files remain at the repository root for reference; the original README is preserved as `README_starter.md`, and working copies are organized in the folders above. No source data has been deleted.

## Requirements

- Python 3.10 or newer; no third-party Python packages.
- Oracle SQL Developer or another Oracle client for database execution.
- A Microsoft account with access to the saved Power BI workspace to view the actual interactive report. Power BI Desktop is only needed if a local PBIX file is required.

## Run Python workflow

From the project root:

```bash
python3 python/clean_expenses.py
python3 python/expense_analysis.py
python3 -m unittest discover -s tests -v
```

The cleaner writes `data/expenses_cleaned.csv` and `reports/data_quality_report.md`. The analysis writes `reports/insights_summary.md`. Optional paths are supported, for example `python3 python/clean_expenses.py --input data/expenses_raw.csv --output /tmp/clean.csv --report /tmp/quality.md`.

## Oracle workflow

Run in a dedicated Oracle schema, in this order:

1. `sql/create_tables.sql` (once; creates tables and indexes).
2. Import `data/expenses_cleaned.csv` into `EXPENSES` using SQL Developer's table import wizard. Map columns by name. Set `expense_date` to `YYYY-MM-DD`, and ensure amount is numeric. The CSV header includes `category`.
3. `sql/insert_budget.sql`.
4. `sql/expense_queries.sql` for summaries and reconciliation.
5. `sql/budget_procedure.sql` to compile and call the procedure. Enable DBMS Output.

The import wizard and SQL scripts have not been run against an Oracle server in this environment. Do not rerun the table creation script in a schema that already has these tables unless you deliberately clean up that schema first.

## Power BI workflow

The Power BI Web semantic model and report were created in **My workspace** after sign-in. The report contains expense, refund, net spending, and transaction-count cards; a category spending donut; monthly net spending trend; monthly budget comparison; category and payment-method slicers; and a transaction table. Open the [saved Personal Expense Tracker Dashboard](https://app.powerbi.com/groups/me/reports/630b0737-3864-43f3-a26e-20ef637f8310/306a9f5aebd6a993a038?experience=power-bi) while signed into the same account. The report was saved and visually checked. Power BI showed that PBIX export was starting, but no `.pbix` appeared in the project or Downloads, so a local PBIX is not claimed. The detailed status is in `powerbi/dashboard_status.md`. The live report was saved in the browser service; no local screenshot or PDF export was stored. Microsoft documents [CSV import](https://learn.microsoft.com/en-us/power-bi/connect-data/service-comma-separated-value-files) and [web semantic model editing](https://learn.microsoft.com/en-us/power-bi/transform-model/service-edit-data-models).

## Testing and reports

- Test suite: `tests/test_expenses.py`.
- Test results: `reports/testing_report.md`.
- Quality checks: `reports/data_quality_report.md`.
- Calculated findings: `reports/insights_summary.md`.
- Academic write-up: `documentation/project_report.md`.

The Python suite passed. Power BI Web visuals and model calculations were verified in the saved report. Oracle execution remains pending; local PBIX export was not confirmed. See `reports/testing_report.md` for actual results.

## Screenshots

The Power BI report is saved in the web workspace. The `screenshots/` directory is reserved for genuine screenshots; none were exported into the repository. No placeholder images are provided.

## GitHub readiness

`.gitignore` excludes caches, local environments, secrets files, logs, and PBIX binaries. Review the repository contents before publishing. This project has not been pushed or published.
