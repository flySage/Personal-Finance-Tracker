# Data Dictionary

## Raw inputs

| File | Grain | Important fields |
|---|---|---|
| `data/raw/raw_transactions.csv` | One raw ledger row | `txn_id`, `txn_date`, `account`, `txn_type`, `dr_cr`, `amount`, `category`, `merchant`, `payment_method`, refund/transfer references |
| `data/raw/accounts.csv` | One account | `account_name`, `bank_name`, `account_type`, `opening_balance` |
| `data/raw/budgets.csv` | One raw category-month allocation | `budget_month`, `category`, `budget_amount` |

## Clean / curated files

| File | Purpose |
|---|---|
| `transactions_clean.csv` | Standardised accepted transaction rows before the category enrichment join |
| `transactions_categorised.csv` | Accepted transactions with `category_name`, `category_source` and `category_raw` |
| `budgets_clean.csv` | Deduplicated budget allocations |
| `accounts_clean.csv` | Standardised account dimension source |
| `rejected_records.csv` | Rows excluded from the accepted transaction fact with `reject_reason` |

## Warehouse tables

| Table | Grain / key fields | Description |
|---|---|---|
| `DIM_DATE` | One calendar day; `date_key` | Calendar attributes including month, week, weekday and month-end flag |
| `DIM_ACCOUNT` | One account; `account_id` | Bank, account type, opening balance and active flag |
| `DIM_CATEGORY` | One category; `category_id` | Category type and budgetability flag |
| `DIM_PAYMENT_METHOD` | One payment method; `payment_method_id` | Payment-method lookup |
| `FACT_TRANSACTION` | One accepted ledger transaction; `txn_id` | Amounts, signed net spend, balance effect and dimensional keys |
| `BUDGET` | One category-month; `budget_id` | Monthly allocation for one budgetable expense category |
| `BUDGET_VS_ACTUAL` | One category-month | Budget, actual net spend, variance, utilisation and status |
| `BUDGET_ALERT` | One non-OK category-month alert | WARNING/BREACH and explanatory message |

## Important fact fields

- `amount`: positive absolute amount stored for the transaction.
- `net_spend_amount`: positive for EXPENSE, negative for REFUND, zero for INCOME and TRANSFER.
- `balance_effect`: signed movement for the account balance; transfer debit/credit legs offset across accounts.
- `category_source`: identifies the categorisation route (rule/manual/default/refund/system).
- `original_txn_id`: references the purchase associated with a refund, when supplied.
- `transfer_ref`: identifies the paired transfer legs.
