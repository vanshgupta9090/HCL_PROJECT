# Power BI DAX measures

The saved Power BI model uses the table names `expenses_cleaned` and `monthly_budget`. These measures use positive stored amounts; refunds are subtracted in net spending. The first six measures were added to the live semantic model and their output was checked in the report.

```DAX
Total Expenses =
CALCULATE(SUM(expenses_cleaned[amount]), expenses_cleaned[transaction_type] = "EXPENSE")

Total Refunds =
CALCULATE(SUM(expenses_cleaned[amount]), expenses_cleaned[transaction_type] = "REFUND")

Net Spending =
[Total Expenses] - [Total Refunds]

Transaction Count =
DISTINCTCOUNT(expenses_cleaned[expense_id])

Budget Amount =
SUM(monthly_budget[budget_amount])

Budget Variance =
[Budget Amount] - [Net Spending]

Budget Status =
IF([Net Spending] > [Budget Amount], "BUDGET BREACH", "WITHIN BUDGET")
```

Use `[Net Spending]` for category and monthly comparisons so refunds reduce actuals. The live report uses the MonthStart relationship described in `data_model.md`. Positive budget variance means some budget remains; negative variance means the month is over budget. The category donut, net-spending trend, budget comparison and KPI cards were checked against the uploaded data. The PBIX export was not confirmed locally.
