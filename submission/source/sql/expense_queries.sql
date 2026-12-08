-- 1. Monthly gross expenses, refunds, and net spending
SELECT TO_CHAR(TRUNC(expense_date, 'MM'), 'YYYY-MM') AS month,
       SUM(CASE WHEN transaction_type = 'EXPENSE' THEN amount ELSE 0 END) AS gross_expenses,
       SUM(CASE WHEN transaction_type = 'REFUND' THEN amount ELSE 0 END) AS refunds,
       SUM(CASE WHEN transaction_type = 'EXPENSE' THEN amount ELSE -amount END) AS net_spending
FROM expenses
GROUP BY TRUNC(expense_date, 'MM') ORDER BY TRUNC(expense_date, 'MM');

-- 2. Net spending by category
SELECT category,
       SUM(CASE WHEN transaction_type = 'EXPENSE' THEN amount ELSE -amount END) AS net_spending
FROM expenses GROUP BY category ORDER BY net_spending DESC;

-- 3. Activity by payment method
SELECT payment_method, COUNT(*) AS transaction_count,
       SUM(CASE WHEN transaction_type = 'EXPENSE' THEN amount ELSE 0 END) AS gross_expenses,
       SUM(CASE WHEN transaction_type = 'REFUND' THEN amount ELSE 0 END) AS refunds
FROM expenses GROUP BY payment_method ORDER BY payment_method;

-- 4. Refund details and totals
SELECT expense_id, expense_date, description, amount, payment_method, category
FROM expenses WHERE transaction_type = 'REFUND' ORDER BY expense_date;
SELECT SUM(amount) AS total_refunds FROM expenses WHERE transaction_type = 'REFUND';

-- 5. Budget versus monthly actual net spending
WITH actual AS (
  SELECT TRUNC(expense_date, 'MM') AS budget_month,
         SUM(CASE WHEN transaction_type = 'EXPENSE' THEN amount ELSE -amount END) AS net_spending
  FROM expenses GROUP BY TRUNC(expense_date, 'MM')
)
SELECT b.budget_month, b.budget_amount, NVL(a.net_spending, 0) AS net_spending,
       b.budget_amount - NVL(a.net_spending, 0) AS remaining_budget,
       CASE WHEN NVL(a.net_spending, 0) > b.budget_amount THEN 'BREACH' ELSE 'WITHIN BUDGET' END AS budget_status
FROM monthly_budget b LEFT JOIN actual a ON a.budget_month = b.budget_month
ORDER BY b.budget_month;

-- 6. Transactions needing review
SELECT * FROM expenses WHERE category = 'Uncategorised' ORDER BY expense_date;

-- Reconciliation totals for comparison with Python and Power BI
SELECT COUNT(*) AS transaction_count,
       SUM(CASE WHEN transaction_type = 'EXPENSE' THEN amount ELSE 0 END) AS gross_expenses,
       SUM(CASE WHEN transaction_type = 'REFUND' THEN amount ELSE 0 END) AS refunds,
       SUM(CASE WHEN transaction_type = 'EXPENSE' THEN amount ELSE -amount END) AS net_spending
FROM expenses;
