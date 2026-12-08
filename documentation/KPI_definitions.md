# KPI definitions

| KPI | Definition |
|---|---|
| Total Expenses | Sum of amounts where transaction type is `EXPENSE`. |
| Total Refunds | Sum of positive amounts where transaction type is `REFUND`. |
| Net Spending | Total Expenses minus Total Refunds. |
| Transaction Count | Distinct count of `expense_id`. |
| Budget Amount | Configured budget for the selected month. |
| Budget Variance | Budget Amount minus Net Spending; positive means remaining budget. |
| Budget Breach | Net Spending is greater than Budget Amount. |

Refunds remain positive in source data to make their original value clear; business calculations subtract them.
