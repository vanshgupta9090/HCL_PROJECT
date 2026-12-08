# Oracle SQL and PL/SQL documentation

## Schema

`EXPENSES` stores transaction facts: a numeric primary key, date, description, positive `NUMBER(10,2)` amount, checked transaction type (`EXPENSE` or `REFUND`), checked payment method (`UPI`, `CARD`, `CASH`), and category. `MONTHLY_BUDGET` stores a month-start date primary key and a non-negative monthly amount. Indexes support expense-date and category analysis.

## Queries

`expense_queries.sql` includes monthly gross/refund/net totals, category net spending, payment-method counts and totals, refund details, monthly budget comparison, uncategorised transactions, and transaction reconciliation. Refunds are subtracted in all net calculations.

## Budget procedure

`check_monthly_budget(p_month DATE)` rejects a NULL date with application error -20001, truncates the date to a month start, reports a clear message if no budget exists, and sums transaction values from month start (inclusive) to the next month start (exclusive). The range includes all month-end dates. It prints BUDGET BREACH when net spend exceeds budget and WITHIN BUDGET otherwise.

## Oracle run order

1. `create_tables.sql` once in a dedicated project schema.
2. Import the cleaned CSV into `EXPENSES` with ISO date parsing (`YYYY-MM-DD`).
3. `insert_budget.sql` to seed/update three sample budgets.
4. `expense_queries.sql` to inspect results and compare totals.
5. `budget_procedure.sql` with DBMS Output enabled.

## Verification status

Scripts were reviewed for Oracle types, constraints, date functions, and PL/SQL logic, but static review is not database execution. No Oracle SQL*Plus executable or database connection was available in this run. Reconciliation target: 30 transactions, INR 20,963 gross expenses, INR 400 refunds, INR 20,563 net spending.
