# Power BI data model

Load `data/expenses_cleaned.csv` as **Expenses** and `data/monthly_budget.csv` as **MonthlyBudget**. Set IDs as whole numbers, dates as Date, and amounts as fixed decimal/currency.

## Model saved in Power BI Web

The deployed web model uses the imported table names `expenses_cleaned` and `monthly_budget`. It contains 30 transaction rows and 3 budget rows. A calculated column groups each transaction by month start:

```DAX
MonthStart = DATE(YEAR(expenses_cleaned[expense_date]), MONTH(expenses_cleaned[expense_date]), 1)
```

An active many-to-one, single-direction relationship connects `expenses_cleaned[MonthStart]` to the unique `monthly_budget[budget_month]` values. This was verified in the model and used by the saved monthly budget comparison chart. The existing Power BI report link and visual list are in `dashboard_status.md`.

The calendar and DimMonth design below remains a recommended extension for a larger, multi-year report. The saved sample report uses the direct month-start relationship because the sample covers only three months.

Create a calendar table with one row per date in the transaction range, mark it as a date table, and add a month-start column:

```DAX
Calendar = CALENDAR(MIN(Expenses[expense_date]), MAX(Expenses[expense_date]))
MonthStart = DATE(YEAR(Calendar[Date]), MONTH(Calendar[Date]), 1)
```

Create the unique month dimension:

```DAX
DimMonth =
DISTINCT(SELECTCOLUMNS(Calendar, "MonthStart", Calendar[MonthStart]))
```

Relationships (single direction, one-to-many):

- `DimMonth[MonthStart]` to `Calendar[MonthStart]`.
- `DimMonth[MonthStart]` to `MonthlyBudget[budget_month]`.
- `Calendar[Date]` to `Expenses[expense_date]`.

Use `DimMonth[MonthStart]` on monthly visuals. This gives monthly budget values and date-filtered transaction values through one month dimension. Category and payment-method slicers filter the expense fact table.

```mermaid
erDiagram
    DIMMONTH ||--o{ CALENDAR : month
    DIMMONTH ||--o{ MONTHLY_BUDGET : budget_month
    CALENDAR ||--o{ EXPENSES : expense_date
    DIMMONTH { date MonthStart }
    CALENDAR { date Date }
    EXPENSES { number expense_id date expense_date string description decimal amount string transaction_type string payment_method string category }
    MONTHLY_BUDGET { date budget_month decimal budget_amount }
```

The original CSV files remain unchanged at project root; the organized copies under `data/` are used by the scripts and dashboard workflow.
