-- Example monthly budgets; MERGE makes this seed script safe to rerun.
MERGE INTO monthly_budget b
USING (
    SELECT DATE '2026-01-01' budget_month, 5000 budget_amount FROM dual UNION ALL
    SELECT DATE '2026-02-01', 6000 FROM dual UNION ALL
    SELECT DATE '2026-03-01', 5500 FROM dual
) s
ON (b.budget_month = s.budget_month)
WHEN MATCHED THEN UPDATE SET b.budget_amount = s.budget_amount
WHEN NOT MATCHED THEN INSERT (budget_month, budget_amount) VALUES (s.budget_month, s.budget_amount);
COMMIT;
