# Data Quality and Reconciliation

## 1. Row-count control

| Stage | Rows |
|---|---:|
| Raw transaction rows | 852 |
| Accepted transaction fact rows | 815 |
| Rejected transaction rows | 37 |
| Reconciliation | 852 = 815 + 37 — PASS |

## 2. Rejection reasons

| Reason | Rows |
|---|---:|
| Duplicate row | 20 |
| Missing amount | 5 |
| Invalid date | 4 |
| Out of period | 3 |
| Zero amount | 3 |
| Test entry | 2 |
| **Total** | **37** |

## 3. Standardisation recorded by the source cleaning stage

| Rule | Rows changed |
|---|---:|
| Whitespace trimmed | 84 |
| Transaction type re-cased | 52 |
| Payment method re-cased | 47 |
| Indian date format converted | 65 |
| Thousands separators removed | 39 |
| Negative amount sign corrected | 8 |
| Missing payment method set to Unknown | 10 |
| Merchant spelling standardised | 53 |

A row may be affected by more than one correction rule, so the correction counts are not additive row totals.

## 4. Budget controls

The raw budget file contains 145 rows. One duplicate is removed, leaving 144 category-month rows (12 categories × 12 months). The warehouse has 70 OK rows, 40 WARNING rows and 34 BREACH rows.

## 5. Integrity and KPI semantics

- The supplied quality report records zero debit/credit-direction inconsistencies.
- Refunds are linked to their original purchase where the source reference is available; one source row is noted as lacking a linked original.
- Transfers are excluded from P&L metrics while their account-balance effect is retained.
- Missing payment methods are labelled Unknown rather than rejecting the transaction.
- The month filter uses calendar month keys; the source SQL view demonstrates half-open month boundaries (`>= first day` and `< first day of next month`).
- Uncategorised spend remains in the fact table and is visible as a data-quality metric.

## 6. Warehouse row controls

| Table | Rows |
|---|---:|
| DIM_DATE | 365 |
| DIM_ACCOUNT | 5 |
| DIM_CATEGORY | 18 |
| DIM_PAYMENT_METHOD | 7 |
| FACT_TRANSACTION | 815 |
| BUDGET / BUDGET_VS_ACTUAL | 144 / 144 |
| BUDGET_ALERT | 74 |

The automated checks verify these counts, key financial totals, monthly reconciliation against the supplied Python monthly export and SQLite foreign-key integrity.
