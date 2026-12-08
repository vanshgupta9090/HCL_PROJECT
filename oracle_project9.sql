-- HCLTech Project 9: Personal Expense Tracker and Budget Dashboard
-- Run this script in Oracle SQL Developer.

CREATE TABLE expenses (
    expense_id       NUMBER PRIMARY KEY,
    expense_date     DATE NOT NULL,
    description      VARCHAR2(150),
    amount           NUMBER(10,2) NOT NULL,
    transaction_type VARCHAR2(10) CHECK (transaction_type IN ('EXPENSE','REFUND')),
    payment_method   VARCHAR2(20),
    category         VARCHAR2(30)
);

CREATE TABLE monthly_budget (
    budget_month DATE PRIMARY KEY,
    budget_amount NUMBER(10,2) NOT NULL
);

-- Example monthly budgets
INSERT INTO monthly_budget VALUES (DATE '2026-01-01', 5000);
INSERT INTO monthly_budget VALUES (DATE '2026-02-01', 6000);
INSERT INTO monthly_budget VALUES (DATE '2026-03-01', 5500);
COMMIT;

-- Monthly net spending: refunds are subtracted from expenses.
CREATE OR REPLACE VIEW monthly_expense_summary AS
SELECT
    TRUNC(expense_date, 'MM') AS month_start,
    SUM(CASE
        WHEN transaction_type = 'EXPENSE' THEN amount
        WHEN transaction_type = 'REFUND' THEN -amount
        ELSE 0
    END) AS net_spend
FROM expenses
GROUP BY TRUNC(expense_date, 'MM');

-- Monthly totals by category
SELECT
    TO_CHAR(TRUNC(expense_date, 'MM'), 'YYYY-MM') AS month,
    category,
    SUM(CASE
        WHEN transaction_type = 'EXPENSE' THEN amount
        WHEN transaction_type = 'REFUND' THEN -amount
        ELSE 0
    END) AS net_spend
FROM expenses
GROUP BY TRUNC(expense_date, 'MM'), category
ORDER BY month, net_spend DESC;

-- Find transactions that still need categorisation
SELECT *
FROM expenses
WHERE category = 'Uncategorised';

-- PL/SQL budget check for a selected month.
SET SERVEROUTPUT ON;

CREATE OR REPLACE PROCEDURE check_monthly_budget (
    p_month IN DATE
)
AS
    v_budget NUMBER(10,2);
    v_spend  NUMBER(10,2);
BEGIN
    SELECT budget_amount
    INTO v_budget
    FROM monthly_budget
    WHERE budget_month = TRUNC(p_month, 'MM');

    SELECT NVL(SUM(
        CASE
            WHEN transaction_type = 'EXPENSE' THEN amount
            WHEN transaction_type = 'REFUND' THEN -amount
            ELSE 0
        END
    ), 0)
    INTO v_spend
    FROM expenses
    WHERE expense_date >= TRUNC(p_month, 'MM')
      AND expense_date < ADD_MONTHS(TRUNC(p_month, 'MM'), 1);

    DBMS_OUTPUT.PUT_LINE('Month: ' || TO_CHAR(TRUNC(p_month, 'MM'), 'YYYY-MM'));
    DBMS_OUTPUT.PUT_LINE('Budget: Rs. ' || TO_CHAR(v_budget));
    DBMS_OUTPUT.PUT_LINE('Net spending: Rs. ' || TO_CHAR(v_spend));

    IF v_spend > v_budget THEN
        DBMS_OUTPUT.PUT_LINE('BUDGET BREACH: Budget exceeded.');
    ELSE
        DBMS_OUTPUT.PUT_LINE('WITHIN BUDGET: Spending is within limit.');
    END IF;
EXCEPTION
    WHEN NO_DATA_FOUND THEN
        DBMS_OUTPUT.PUT_LINE('No budget is defined for this month.');
END;
/

-- Test the procedure for all three months.
BEGIN
    check_monthly_budget(DATE '2026-01-01');
    check_monthly_budget(DATE '2026-02-01');
    check_monthly_budget(DATE '2026-03-01');
END;
/

-- Reconciliation: compare totals imported into Oracle with the cleaned CSV.
SELECT
    COUNT(*) AS transaction_count,
    SUM(CASE WHEN transaction_type = 'EXPENSE' THEN amount ELSE 0 END) AS gross_expenses,
    SUM(CASE WHEN transaction_type = 'REFUND' THEN amount ELSE 0 END) AS refunds,
    SUM(CASE
        WHEN transaction_type = 'EXPENSE' THEN amount
        WHEN transaction_type = 'REFUND' THEN -amount
        ELSE 0
    END) AS net_spending
FROM expenses;
