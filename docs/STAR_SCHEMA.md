# Star Schema and Relationships

```text
                 DIM_DATE
                    |
DIM_ACCOUNT ---- FACT_TRANSACTION ---- DIM_CATEGORY
                    |
             DIM_PAYMENT_METHOD

DIM_CATEGORY ---- BUDGET ---- BUDGET_VS_ACTUAL ---- DIM_DATE
                       \             |
                        \------ BUDGET_ALERT
```

## Fact grain
`FACT_TRANSACTION` stores exactly one accepted transaction per `txn_id`. The dimensional keys identify the transaction date, account, category and payment method.

## Relationships
- `FACT_TRANSACTION.date_key` → `DIM_DATE.date_key` (many-to-one)
- `FACT_TRANSACTION.account_id` → `DIM_ACCOUNT.account_id` (many-to-one)
- `FACT_TRANSACTION.category_id` → `DIM_CATEGORY.category_id` (many-to-one)
- `FACT_TRANSACTION.payment_method_id` → `DIM_PAYMENT_METHOD.payment_method_id` (many-to-one)
- `BUDGET.category_id` → `DIM_CATEGORY.category_id` (many-to-one)
- `BUDGET_VS_ACTUAL.budget_id` → `BUDGET.budget_id` (one-to-one output row)
- `BUDGET_VS_ACTUAL.date_key` → `DIM_DATE.date_key` (many-to-one)
- `BUDGET_ALERT` identifies the same category-month allocation and status in the alert output.

## Measures
- Gross Expense = sum of transaction amount where `txn_type = 'EXPENSE'`.
- Total Refunds = sum of transaction amount where `txn_type = 'REFUND'`.
- Net Expense = sum of `net_spend_amount`.
- Total Income = sum of transaction amount where `txn_type = 'INCOME'`.
- Net Savings = Total Income − Net Expense.
- Budget Utilisation = Actual Net Spend / Budget Amount × 100.
- Budget Variance = Budget Amount − Actual Net Spend.
