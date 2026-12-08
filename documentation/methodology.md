# Methodology and architecture

## Tools

Python standard library (`csv`, `datetime`, `decimal`, `argparse`, `unittest`), Oracle SQL and PL/SQL scripts, and Microsoft Power BI Web for the final interactive report. No third-party package is required for the Python data workflow.

## Architecture and flow

```mermaid
flowchart LR
    A[Raw CSV] --> B[Python validation]
    B --> C[Categorization and rounding]
    C --> D[Cleaned CSV]
    B --> E[Data quality report]
    D --> F[Oracle expenses table]
    G[Monthly budgets] --> H[Oracle budget procedure]
    F --> H
    D --> I[Power BI model]
    G --> I
    I --> J[Dashboard]
```

## Processing method

The cleaner checks the exact input header, required fields, unique IDs, ISO dates, positive finite decimal amounts, supported transaction types, and supported payment methods. It collects row-level errors and stops if invalid rows exist, preventing silent data loss. Valid amounts are rounded to cents using decimal half-up rounding. Descriptions are categorized by ordered keyword groups; unrecognized descriptions remain `Uncategorised`.

The analysis reads the cleaned CSV and reports transaction count, gross expenses, refunds, net spending, monthly totals, category totals, and payment-method totals. Refund rows remain positive in storage but are subtracted in net calculations.
