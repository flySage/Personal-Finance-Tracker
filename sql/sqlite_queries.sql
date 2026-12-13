-- Portable SQLite analytical queries for the supplied 2025 ledger.

-- Q1. Monthly income, gross expense, refunds, net expense and savings.
SELECT * FROM v_monthly_summary ORDER BY year_month;

-- Q2. Net expense by category (refunds reduce the category total).
SELECT category_name, gross_expense, refunds, net_spend
FROM v_category_spend
WHERE net_spend <> 0
ORDER BY net_spend DESC;

-- Q3. Budget status counts and overspend list.
SELECT budget_status, COUNT(*) AS category_months
FROM budget_vs_actual
GROUP BY budget_status
ORDER BY budget_status;

SELECT b.year_month, c.category_name, b.budget_amount, b.actual_net_spend,
       b.variance_amount, b.utilisation_pct, b.budget_status
FROM budget_vs_actual b
JOIN dim_category c ON c.category_id=b.category_id
WHERE b.budget_status='BREACH'
ORDER BY b.utilisation_pct DESC;

-- Q4. Payment-method mix for purchases only (transfers are excluded).
SELECT * FROM v_payment_mix ORDER BY gross_expense DESC;

-- Q5. Top merchants by gross purchase value.
SELECT merchant, COUNT(*) AS purchases, SUM(amount) AS gross_value
FROM fact_transaction
WHERE txn_type='EXPENSE'
GROUP BY merchant
ORDER BY gross_value DESC
LIMIT 10;

-- Q6. Current account balances; a negative credit-card balance is outstanding debt.
SELECT * FROM v_account_balance ORDER BY account_id;

-- Q7. Refunds and their original purchases.
SELECT r.txn_id AS refund_id, r.txn_datetime AS refund_date,
       o.txn_id AS original_purchase_id, o.txn_datetime AS purchase_date,
       r.amount AS refund_amount, c.category_name, r.merchant
FROM fact_transaction r
JOIN fact_transaction o ON o.txn_id=r.original_txn_id
JOIN dim_category c ON c.category_id=r.category_id
WHERE r.txn_type='REFUND'
ORDER BY r.txn_datetime;
