# Data quality report

## Validation result

**PASS** — input file passed required-column, missing-value, duplicate-ID, date, amount, transaction-type, and payment-method checks.

- Source rows: 30
- Valid rows written: 30
- Missing required values: 0
- Duplicate IDs: 0
- Refund rows preserved: 2
- Uncategorised rows: 2

## Category counts

| Category | Rows |
|---|---:|
| Food | 9 |
| Transport | 6 |
| Shopping | 4 |
| Utilities | 5 |
| Health | 2 |
| Entertainment | 1 |
| Fitness | 1 |
| Uncategorised | 2 |

## Notes

Rules are keyword-based and run in the order defined in `python/clean_expenses.py`. Unmatched descriptions remain `Uncategorised`; no transaction rows are silently dropped. The program stops with a row-level error list when any input row is invalid.
