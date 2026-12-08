# Power BI dashboard status

## Saved web report

- **Report:** Personal Expense Tracker Dashboard
- **Semantic model:** Personal Expense Tracker Model
- **Workspace:** My workspace
- **Report link:** [Open in Power BI](https://app.powerbi.com/groups/me/reports/630b0737-3864-43f3-a26e-20ef637f8310/306a9f5aebd6a993a038?experience=power-bi)
- **Status:** Saved and checked in reader view on 8 December 2026.

The model contains 30 rows from `expenses_cleaned.csv` and 3 rows from `monthly_budget.csv`. It has an active many-to-one relationship from `expenses_cleaned[MonthStart]` to `monthly_budget[budget_month]`.

The saved report includes four KPI cards (expenses, refunds, net spending, transaction count), a category spending donut, a monthly net-spending line chart, a monthly budget-versus-actual column chart, category and payment-method slicers, and a transaction details table. The visuals show the refund transaction and use refund-aware net spending.

Verified source totals are INR 20,963 expenses, INR 400 refunds, INR 20,563 net spending, and 30 transactions. The month chart compares net spending of INR 6,249 / 7,700 / 6,614 with budgets of INR 5,000 / 6,000 / 5,500 for January / February / March 2026. All three sample months exceed their example budgets. Power BI's KPI cards currently abbreviate totals to `21K`; exact values are in the local data analysis reports.

## Files not exported locally

Power BI displayed an “exporting to .pbix” notice. The browser did not provide a downloadable file to this session, and no `.pbix` was found in the project folder or Downloads. A local PBIX export is **not confirmed**. No report screenshot or PDF export was saved into `screenshots/` or `submission/`.

If a PBIX file is required for submission, open the report or model while signed into the same account and retry **File → Download this file**. Confirm the downloaded file opens in Power BI Desktop before treating the export as complete.
