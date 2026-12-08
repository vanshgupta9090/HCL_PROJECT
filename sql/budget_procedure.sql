SET SERVEROUTPUT ON;
CREATE OR REPLACE PROCEDURE check_monthly_budget (p_month IN DATE) AS
    v_month DATE;
    v_budget monthly_budget.budget_amount%TYPE;
    v_spend NUMBER(12,2);
BEGIN
    IF p_month IS NULL THEN
        RAISE_APPLICATION_ERROR(-20001, 'A month is required.');
    END IF;
    v_month := TRUNC(p_month, 'MM');
    BEGIN
        SELECT budget_amount INTO v_budget
        FROM monthly_budget WHERE budget_month = v_month;
    EXCEPTION
        WHEN NO_DATA_FOUND THEN
            DBMS_OUTPUT.PUT_LINE('No budget is configured for ' || TO_CHAR(v_month, 'YYYY-MM') || '.');
            RETURN;
    END;
    SELECT NVL(SUM(CASE WHEN transaction_type = 'EXPENSE' THEN amount ELSE -amount END), 0)
      INTO v_spend
      FROM expenses
     WHERE expense_date >= v_month AND expense_date < ADD_MONTHS(v_month, 1);
    DBMS_OUTPUT.PUT_LINE('Month: ' || TO_CHAR(v_month, 'YYYY-MM'));
    DBMS_OUTPUT.PUT_LINE('Budget: INR ' || TO_CHAR(v_budget, 'FM999999990.00'));
    DBMS_OUTPUT.PUT_LINE('Net spending: INR ' || TO_CHAR(v_spend, 'FM999999990.00'));
    IF v_spend > v_budget THEN
        DBMS_OUTPUT.PUT_LINE('Status: BUDGET BREACH');
    ELSE
        DBMS_OUTPUT.PUT_LINE('Status: WITHIN BUDGET');
    END IF;
END;
/

-- Manual demonstration calls after loading budget and transaction data.
BEGIN
    check_monthly_budget(DATE '2026-01-01');
    check_monthly_budget(DATE '2026-02-01');
    check_monthly_budget(DATE '2026-03-01');
    check_monthly_budget(DATE '2026-04-01'); -- exercises no-budget handling
END;
/
-- Null input validation can be checked separately; expected application error -20001:
-- BEGIN check_monthly_budget(NULL); END;
-- /
