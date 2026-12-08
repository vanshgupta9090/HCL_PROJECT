# Entity relationship diagram

```mermaid
erDiagram
    MONTHLY_BUDGET {
        DATE budget_month PK
        NUMBER budget_amount
    }
    EXPENSES {
        NUMBER expense_id PK
        DATE expense_date
        VARCHAR description
        NUMBER amount
        VARCHAR transaction_type
        VARCHAR payment_method
        VARCHAR category
    }
```

The supplied design has no foreign key between individual transactions and monthly budgets because the budget is keyed by calendar month, while transactions use their full transaction date. Reporting joins use the truncated transaction month and the budget month. In Power BI, a month dimension serves as a bridge for both facts.
