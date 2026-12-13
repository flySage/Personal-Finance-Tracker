# Personal Expense Tracker and Budget Dashboard — Project Report

## Abstract
This project implements a personal finance analytics workflow over a supplied 2025 INR transaction ledger. The workflow retains both raw and cleaned records, separates income, expenses, refunds and internal transfers, models the accepted transactions in a dimensional warehouse, and compares budgetable expenses against monthly category allocations. A local HTML dashboard presents the results without relying on a Power BI Desktop or Oracle client installation. A SQLite database provides a portable relational implementation, while the supplied Oracle SQL/PLSQL and Power BI PBIP/TMDL source is retained for platform-level study.

## 1. Introduction
A transaction list by itself does not explain whether spending is improving, which categories consume the most money or which budgets are repeatedly exceeded. These questions require cleaning, standardised transaction semantics, consistent aggregation and a useful presentation layer. The project applies an auditable data pipeline and presents the results through an interactive dashboard.

## 2. Dataset and preprocessing
The primary source is the 2025 synthetic ledger in the supplied `personal-expense-tracker-main.zip` archive. The raw transaction file contains 852 rows. The accepted fact contains 815 rows and the rejection file contains 37 rows, satisfying the row-count reconciliation `852 = 815 + 37`. The source records include five accounts, transaction type, debit/credit direction, amount, category, merchant, description, payment method and optional original-transaction or transfer references.

The prepared cleaning stage handles duplicate detection, invalid dates, out-of-period dates, missing/zero amounts, test rows, whitespace and case standardisation, date conversion, number formatting, negative-sign correction, missing payment methods and merchant standardisation. Categorisation metadata is retained so inferred categories can be distinguished from manually supplied or default categories.

## 3. Business rules
- Income contributes positively to income totals.
- Expenses contribute to gross expense and net spend.
- Refunds are shown separately and reduce net spend; they are not treated as income.
- Transfers between owned accounts are excluded from income, expense and savings totals.
- Net expense is gross expense less refunds.
- Net savings is income less net expense.
- Missing category mappings are kept as `Uncategorised`.
- A monthly budget is compared only with its corresponding category's net spend.
- Budget status: OK below 80%, WARNING from 80% through 100%, BREACH above 100% utilisation.

## 4. Dimensional model
The star schema contains `DIM_DATE`, `DIM_ACCOUNT`, `DIM_CATEGORY` and `DIM_PAYMENT_METHOD` dimensions and a central `FACT_TRANSACTION`. Budget planning is represented by `BUDGET`; `BUDGET_VS_ACTUAL` and `BUDGET_ALERT` provide reporting/alert outputs. The transaction fact stores amount, signed net-spend effect, balance effect, merchant, description, category source, refund linkage and transfer reference. The model exports are available in `data/warehouse/` and the SQLite database.

## 5. Implementation
Python standard-library code rebuilds `finance_tracker.db` and the dashboard data payload from the checked-in CSVs. SQLite enforces foreign keys and transaction-type constraints and exposes monthly, category, payment-method and account-balance views. The browser dashboard uses locally bundled Chart.js and has four sections: Overview, Expense Analysis, Budget Monitoring and Transactions. The editable Power BI PBIP/TMDL model and source Oracle SQL/PLSQL scripts are also included.

## 6. Results

| KPI | Value |
|---|---:|
| Raw transaction rows | 852 |
| Accepted transaction rows | 815 |
| Rejected rows | 37 |
| Income | ₹892,957.38 |
| Gross expenses | ₹579,236.35 |
| Refunds | ₹37,467.92 |
| Net expenses | ₹541,768.43 |
| Net savings | ₹351,188.95 |
| Savings rate | 39.33% |
| Annual allocated budget | ₹650,400.00 |
| Budgeted actual spend | ₹513,961.45 |
| Budget utilisation | 79.02% |
| Budget breaches | 34 |
| Budget warnings | 40 |
| Uncategorised net spend | ₹27,806.98 (5.13% of net expense) |

Rent is the largest net-spend category at ₹180,000.00, representing 33.22% of net expenses. Food & Dining is the largest discretionary category at ₹72,623.20. January has the highest monthly net expense (₹52,856.88); April has the lowest (₹37,128.76). Personal Care has the highest count of budget breaches (8 category-months). UPI is the highest-value payment method for gross purchases (₹199,458.77; 34.43%).

## 7. Data quality and validation
The raw-to-clean reconciliation passes at 852 = 815 + 37. The warehouse contains 365 date rows, 5 account rows, 18 category rows, 7 payment-method rows and 815 transaction facts. Budget outputs contain 144 category-month rows and 74 warning/breach alert rows. The automated tests check row counts, totals, status counts, referential integrity and the monthly KPI view against the supplied source reconciliation file.

## 8. Limitations
The ledger is synthetic and covers only calendar year 2025. Forecasts and claims about future real spending are outside this dataset. Oracle scripts and the PBIP source are packaged but not executed as part of the offline rebuild. SQLite and the browser dashboard are the functional local runtime for this delivery.

## 9. Conclusion
The project converts a mixed transaction ledger into a clean and auditable analytics model. By treating refunds and transfers separately, retaining uncategorised transactions and measuring budgets at category-month grain, it produces consistent KPIs and useful budget alerts. The offline dashboard makes those outputs accessible without installing platform-specific desktop applications.
