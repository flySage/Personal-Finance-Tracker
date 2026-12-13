# Source archive usage and data provenance

This new project was rebuilt from the two ZIP archives supplied with the task.

## Primary data and model source

`personal-expense-tracker-main.zip` is the authoritative source for the new project data. The project uses its 2025 INR ledger and the prepared star-schema exports:

- Raw inputs: `data/raw/raw_transactions.csv`, `budgets.csv`, `accounts.csv`
- Cleaned and categorised records: `data/clean/transactions_clean.csv`, `transactions_categorised.csv`, `budgets_clean.csv`, `accounts_clean.csv`, `rejected_records.csv`
- Warehouse / Power BI model tables: `powerbi/data/*.csv`
- Editable Power BI Project (PBIP/TMDL): `powerbi/Expense_Dashboard/`
- Oracle SQL and PL/SQL logic: `sql/` and `plsql/`

The Power BI PDF, workbook and two screenshots are retained in `powerbi/` as supporting source-archive evidence.

## How the first ZIP was used

`Finance-Tracker-Project-main.zip` was reviewed for its three-page dashboard structure (Financial Overview, Expense Analysis, Budget Monitoring), browser-only dashboard pattern, and report layout. That structure informed the new offline dashboard. Its transaction CSV is a separate synthetic 2026 dataset, so it was deliberately **not merged** with the 2025 ledger above; merging the two unrelated test ledgers would distort totals, date ranges and budget comparisons.

## Reconciliation policy

All displayed amounts in this project are generated from the 2025 source archive's prepared `fact_transaction.csv`, dimensions and budget exports. The raw/clean/rejected counts are based on the matching 2025 raw and clean source files. Transfers are excluded from income and expense KPIs; refunds reduce net spending; budgets are evaluated only for the budgetable expense categories.

## Separate 2026 reference dataset from the first ZIP

A compact reference copy is kept in `source_reference/alternate_2026/`: 1,002 raw expenses, 1,000 accepted expense rows, 132 budget rows, the provided PBIP model and the provided PBIX package. It is kept separate from the 2025 primary model because its schema and test period are different. The PBIX package contains embedded `DataModel` and report-page definitions, but it was not refreshed or revalidated as part of this offline rebuild. It is clearly labelled as a reference artefact, not the native report for the 2025 primary dataset.
