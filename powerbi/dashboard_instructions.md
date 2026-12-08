# Power BI Web dashboard instructions

The interactive report has been built and saved in the official Power BI service. Open the [Personal Expense Tracker Dashboard](https://app.powerbi.com/groups/me/reports/630b0737-3864-43f3-a26e-20ef637f8310/306a9f5aebd6a993a038?experience=power-bi) while signed into the same account. It was checked in reader view after saving. The semantic model is named `Personal Expense Tracker Model` and includes the 30 cleaned transaction rows and 3 monthly budgets. See `dashboard_status.md` for verified contents and export status.

The report was created in the browser, so Power BI Desktop is not required to view it. Microsoft documents CSV import and browser-based semantic model editing in its [CSV import guide](https://learn.microsoft.com/en-us/power-bi/connect-data/service-comma-separated-value-files) and [semantic model editing guide](https://learn.microsoft.com/en-us/power-bi/transform-model/service-edit-data-models).

## Sign-in and import

1. Open [app.powerbi.com](https://app.powerbi.com/) and sign in with a work or school Microsoft account that has access to a workspace. Do not share your password with anyone.
2. To recreate the model, upload `data/expenses_cleaned.csv` and `data/monthly_budget.csv` as separate tables.
3. The budget rows are 2026-01-01 / INR 5,000; 2026-02-01 / INR 6,000; 2026-03-01 / INR 5,500.
4. The saved web model uses a calculated `MonthStart` column on `expenses_cleaned` related many-to-one to `monthly_budget[budget_month]` with an active, single-direction relationship.
5. The saved model's table names are `expenses_cleaned` and `monthly_budget`; measures are documented in `dax_measures.md`.

## Report page layout

- Title: **PERSONAL EXPENSE TRACKER & BUDGET DASHBOARD**
- Subtitle: **HCLTech Data Analyst Academic Project | Synthetic sample data**
- Top row: Total Expenses, Total Refunds, Net Spending, Transaction Count cards.
- Main left: Category-wise spending donut with category legend.
- Main right: Monthly Net Spending line chart using the month dimension.
- Lower center: Budget Amount versus Net Spending clustered column chart by month.
- Filters: Category and Payment Method slicers.
- Bottom: Transaction details table with date, description, category, transaction type, payment method, and amount.

The saved report uses the recommended page elements and a muted canvas. The default card units display totals rounded to thousands (for example, 21K); exact reconciled values remain INR 20,963 expenses, INR 400 refunds, and INR 20,563 net spending. Refund amounts remain positive in the refund card and are subtracted in net calculations.

## Save and verify

The saved report is named `Personal Expense Tracker Dashboard` in My workspace. Power BI displayed an “exporting to .pbix” notice, but the browser did not provide a download event and no PBIX file was found in the project or Downloads. A local PBIX export is therefore not confirmed. No screenshot or PDF export was stored in this repository. If a local PBIX is required, sign into the same workspace and retry **File → Download this file**, then verify that the downloaded file opens in Power BI Desktop.
