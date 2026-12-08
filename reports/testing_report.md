# Testing report

Independent Python verification was run on 2026-12-08. The test suite completed with **13 passed, 0 failed**. Python source compilation and both command-line workflows completed successfully. The Power BI Web model and report were also created, saved, and visually checked. Oracle execution remains pending because no Oracle connection was available. A local PBIX export was attempted but not confirmed.

| Test ID | Test description | Expected result | Actual result | Status | Remarks |
|---|---|---|---|---|---|
| PY-01 | Required columns and valid row | Valid row accepted; date and amount normalized | Accepted; date `2026-01-31`, amount `10.25` | PASS | Automated |
| PY-02 | Missing required value | Validation error; no silent omission | Validation error raised | PASS | Automated |
| PY-03 | Duplicate transaction ID | Duplicate rejected | Duplicate rejected | PASS | Automated |
| PY-04 | Numeric ID equivalence (`1` and `01`) | Oracle numeric duplicate rejected | Duplicate rejected | PASS | Automated |
| PY-05 | Non-numeric transaction ID | Validation error | Validation error raised | PASS | Automated |
| PY-06 | Incorrect date format | Validation error | Validation error raised | PASS | Automated |
| PY-07 | Invalid amount text, zero, and rounding to zero | Validation error | Invalid values rejected | PASS | Automated |
| PY-08 | Unknown description | `Uncategorised` assigned | `Unknown local purchase` classified correctly | PASS | Automated |
| PY-09 | Refund handling | Refund reduces net; row remains represented | 100 expense minus 20 refund = 80 net | PASS | Automated |
| PY-10 | Month-end dates | Jan 31, Feb 28, Mar 31 mapped to calendar month | Three month buckets verified | PASS | Automated |
| PY-11 | Budget statuses | Breach and within-budget outcomes both work | Both branches verified | PASS | Automated |
| PY-12 | Dataset reconciliation | 30 rows; gross 20,963; refunds 400; net 20,563 INR | Exact Decimal results match | PASS | Automated |
| PY-13 | Cleaner and analysis scripts | Scripts run and generate reports | Both completed | PASS | Executed directly |
| PY-14 | Python syntax compilation | Project Python files compile | `compileall` succeeded | PASS | Executed directly |
| OR-01 | Oracle CSV import and totals | Oracle matches CSV count and sums | Not run; Oracle client/server unavailable | PENDING | Use `sql/expense_queries.sql` reconciliation query |
| OR-02 | Oracle budget procedure for Jan-Mar | Expected monthly net totals and breach status | Not run against Oracle | PENDING | Run with DBMS Output after import and budget seed |
| OR-03 | Oracle no-budget and NULL input cases | April message; NULL raises -20001 | Not run against Oracle | PENDING | Calls are included/commented in procedure script |
| PBI-01 | Power BI model import and measures | 30 transactions, 3 budgets, totals reconcile | Model loaded; 20,963 expenses, 400 refunds, 30 rows observed; net card rounds to 21K | PASS | Saved report in My workspace; exact data totals independently reconciled |
| PBI-02 | Power BI visuals | KPI cards, category donut, month trend, budget chart, slicers, detail table | All listed visuals observed in saved reader report; month chart shows Jan-Mar actuals and budgets | PASS | Report saved and reopened in reader view |
| PBI-03 | Local PBIX export | Download a genuine `.pbix` and confirm file exists | Export notice appeared, but no download event/file was confirmed in the project or Downloads | PENDING | Retry from Power BI if a local PBIX is required |

## Manual verification steps

1. In Power BI Web, open the saved report link in `powerbi/dashboard_status.md`. If a local PBIX is required, retry **File → Download this file** and verify the downloaded file in Power BI Desktop.
2. In Oracle SQL Developer, run table creation in a dedicated schema, import `expenses_cleaned.csv` with date format `YYYY-MM-DD`, seed budgets, run summary/reconciliation queries, and check the PL/SQL outputs.

Oracle results and PBIX export are not marked as passed without execution or file verification.
