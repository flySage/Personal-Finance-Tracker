PRAGMA foreign_keys = ON;

DROP VIEW IF EXISTS v_payment_mix;
DROP VIEW IF EXISTS v_account_balance;
DROP VIEW IF EXISTS v_category_spend;
DROP VIEW IF EXISTS v_monthly_summary;
DROP TABLE IF EXISTS budget_alert;
DROP TABLE IF EXISTS budget_vs_actual;
DROP TABLE IF EXISTS fact_transaction;
DROP TABLE IF EXISTS budget;
DROP TABLE IF EXISTS dim_payment_method;
DROP TABLE IF EXISTS dim_category;
DROP TABLE IF EXISTS dim_account;
DROP TABLE IF EXISTS dim_date;
DROP TABLE IF EXISTS raw_transactions;
DROP TABLE IF EXISTS rejected_records;

CREATE TABLE dim_date (
    date_key INTEGER PRIMARY KEY,
    full_date TEXT NOT NULL UNIQUE,
    day_of_month INTEGER NOT NULL,
    day_name TEXT NOT NULL,
    day_short TEXT NOT NULL,
    day_of_week_num INTEGER NOT NULL CHECK(day_of_week_num BETWEEN 1 AND 7),
    is_weekend TEXT NOT NULL CHECK(is_weekend IN ('Y','N')),
    iso_week_num INTEGER NOT NULL,
    week_start_date TEXT NOT NULL,
    month_num INTEGER NOT NULL,
    month_name TEXT NOT NULL,
    month_short TEXT NOT NULL,
    year_month TEXT NOT NULL,
    month_start_date TEXT NOT NULL,
    quarter_num INTEGER NOT NULL,
    year_num INTEGER NOT NULL,
    is_month_end TEXT NOT NULL CHECK(is_month_end IN ('Y','N'))
);

CREATE TABLE dim_account (
    account_id INTEGER PRIMARY KEY,
    account_name TEXT NOT NULL UNIQUE,
    bank_name TEXT,
    account_type TEXT NOT NULL CHECK(account_type IN ('SAVINGS','CREDIT_CARD','WALLET','CASH')),
    opening_balance REAL NOT NULL DEFAULT 0,
    is_active TEXT NOT NULL DEFAULT 'Y' CHECK(is_active IN ('Y','N'))
);

CREATE TABLE dim_category (
    category_id INTEGER PRIMARY KEY,
    category_name TEXT NOT NULL UNIQUE,
    category_type TEXT NOT NULL CHECK(category_type IN ('INCOME','EXPENSE','TRANSFER')),
    is_budgetable TEXT NOT NULL DEFAULT 'N' CHECK(is_budgetable IN ('Y','N'))
);

CREATE TABLE dim_payment_method (
    payment_method_id INTEGER PRIMARY KEY,
    method_name TEXT NOT NULL UNIQUE
);

CREATE TABLE fact_transaction (
    txn_id TEXT PRIMARY KEY,
    txn_datetime TEXT NOT NULL,
    date_key INTEGER NOT NULL REFERENCES dim_date(date_key),
    account_id INTEGER NOT NULL REFERENCES dim_account(account_id),
    category_id INTEGER NOT NULL REFERENCES dim_category(category_id),
    payment_method_id INTEGER NOT NULL REFERENCES dim_payment_method(payment_method_id),
    txn_type TEXT NOT NULL CHECK(txn_type IN ('INCOME','EXPENSE','REFUND','TRANSFER')),
    dr_cr TEXT NOT NULL CHECK(dr_cr IN ('DR','CR')),
    amount REAL NOT NULL CHECK(amount > 0),
    net_spend_amount REAL NOT NULL,
    balance_effect REAL NOT NULL,
    merchant TEXT,
    description TEXT,
    category_source TEXT,
    original_txn_id TEXT REFERENCES fact_transaction(txn_id),
    transfer_ref TEXT
);

CREATE TABLE budget (
    budget_id INTEGER PRIMARY KEY,
    category_id INTEGER NOT NULL REFERENCES dim_category(category_id),
    budget_month TEXT NOT NULL,
    budget_amount REAL NOT NULL CHECK(budget_amount >= 0),
    UNIQUE(category_id, budget_month)
);

CREATE TABLE budget_vs_actual (
    budget_id INTEGER PRIMARY KEY REFERENCES budget(budget_id),
    date_key INTEGER NOT NULL REFERENCES dim_date(date_key),
    year_month TEXT NOT NULL,
    category_id INTEGER NOT NULL REFERENCES dim_category(category_id),
    budget_amount REAL NOT NULL,
    actual_net_spend REAL NOT NULL,
    variance_amount REAL NOT NULL,
    utilisation_pct REAL NOT NULL,
    budget_status TEXT NOT NULL CHECK(budget_status IN ('OK','WARNING','BREACH'))
);

CREATE TABLE budget_alert (
    alert_id INTEGER PRIMARY KEY,
    date_key INTEGER NOT NULL REFERENCES dim_date(date_key),
    category_id INTEGER NOT NULL REFERENCES dim_category(category_id),
    alert_level TEXT NOT NULL CHECK(alert_level IN ('WARNING','BREACH')),
    utilisation_pct REAL NOT NULL,
    budget_amount REAL NOT NULL,
    actual_net_spend REAL NOT NULL,
    alert_message TEXT NOT NULL
);

CREATE TABLE raw_transactions (
    txn_id TEXT,
    txn_date TEXT,
    account TEXT,
    txn_type TEXT,
    dr_cr TEXT,
    amount TEXT,
    category TEXT,
    merchant TEXT,
    description TEXT,
    payment_method TEXT,
    original_txn_id TEXT,
    transfer_ref TEXT
);

CREATE TABLE rejected_records (
    txn_id TEXT,
    txn_date TEXT,
    amount TEXT,
    merchant TEXT,
    reject_reason TEXT
);

CREATE INDEX ix_fact_date ON fact_transaction(date_key);
CREATE INDEX ix_fact_category ON fact_transaction(category_id);
CREATE INDEX ix_fact_account ON fact_transaction(account_id);
CREATE INDEX ix_fact_payment ON fact_transaction(payment_method_id);
CREATE INDEX ix_fact_type ON fact_transaction(txn_type);
CREATE INDEX ix_budget_month ON budget_vs_actual(year_month);

CREATE VIEW v_monthly_summary AS
SELECT d.year_month,
       COUNT(*) AS txn_count,
       SUM(CASE WHEN f.txn_type='INCOME' THEN f.amount ELSE 0 END) AS total_income,
       SUM(CASE WHEN f.txn_type='EXPENSE' THEN f.amount ELSE 0 END) AS gross_expense,
       SUM(CASE WHEN f.txn_type='REFUND' THEN f.amount ELSE 0 END) AS total_refunds,
       SUM(f.net_spend_amount) AS net_expense,
       SUM(CASE WHEN f.txn_type='INCOME' THEN f.amount ELSE 0 END) - SUM(f.net_spend_amount) AS net_savings
FROM fact_transaction f
JOIN dim_date d ON d.date_key=f.date_key
GROUP BY d.year_month;

CREATE VIEW v_category_spend AS
SELECT c.category_name,
       c.category_type,
       SUM(CASE WHEN f.txn_type='EXPENSE' THEN f.amount ELSE 0 END) AS gross_expense,
       SUM(CASE WHEN f.txn_type='REFUND' THEN f.amount ELSE 0 END) AS refunds,
       SUM(f.net_spend_amount) AS net_spend
FROM fact_transaction f
JOIN dim_category c ON c.category_id=f.category_id
GROUP BY c.category_name, c.category_type;

CREATE VIEW v_account_balance AS
SELECT a.account_id, a.account_name, a.account_type, a.opening_balance,
       COALESCE(SUM(f.balance_effect),0) AS movement,
       a.opening_balance + COALESCE(SUM(f.balance_effect),0) AS closing_balance
FROM dim_account a
LEFT JOIN fact_transaction f ON f.account_id=a.account_id
GROUP BY a.account_id, a.account_name, a.account_type, a.opening_balance;

CREATE VIEW v_payment_mix AS
SELECT p.method_name, COUNT(*) AS transaction_count, SUM(f.amount) AS gross_expense
FROM fact_transaction f
JOIN dim_payment_method p ON p.payment_method_id=f.payment_method_id
WHERE f.txn_type='EXPENSE'
GROUP BY p.method_name;
