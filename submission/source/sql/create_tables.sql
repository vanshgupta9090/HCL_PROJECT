-- Oracle schema for the Personal Expense Tracker.
-- Run once in a dedicated project schema. Re-running CREATE TABLE requires cleanup first.
CREATE TABLE expenses (
    expense_id       NUMBER(10) CONSTRAINT pk_expenses PRIMARY KEY,
    expense_date     DATE NOT NULL,
    description      VARCHAR2(150) NOT NULL,
    amount           NUMBER(10,2) NOT NULL CONSTRAINT ck_expenses_amount CHECK (amount > 0),
    transaction_type VARCHAR2(10) NOT NULL CONSTRAINT ck_expenses_type CHECK (transaction_type IN ('EXPENSE','REFUND')),
    payment_method   VARCHAR2(20) NOT NULL CONSTRAINT ck_expenses_payment CHECK (payment_method IN ('UPI','CARD','CASH')),
    category         VARCHAR2(30) NOT NULL
);
CREATE TABLE monthly_budget (
    budget_month   DATE CONSTRAINT pk_monthly_budget PRIMARY KEY,
    budget_amount  NUMBER(10,2) NOT NULL CONSTRAINT ck_budget_amount CHECK (budget_amount >= 0),
    CONSTRAINT ck_budget_month_start CHECK (budget_month = TRUNC(budget_month, 'MM'))
);
CREATE INDEX ix_expenses_date ON expenses(expense_date);
CREATE INDEX ix_expenses_category ON expenses(category);
