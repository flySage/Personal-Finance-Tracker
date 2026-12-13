# Software Requirements Specification

## 1. Purpose
The system converts a personal transaction ledger into an auditable financial data model and a dashboard that supports income/expense review, spending analysis and budget control.

## 2. Functional requirements
- **FR-01 Data intake:** read raw transaction, budget and account CSV files.
- **FR-02 Validation:** preserve duplicate, invalid, zero-value, test and out-of-period rows in a rejection file.
- **FR-03 Standardisation:** normalise transaction types, dates, amounts, merchant names and missing payment methods.
- **FR-04 Categorisation:** retain category assignment and its source; use an explicit `Uncategorised` bucket when no rule applies.
- **FR-05 Transaction semantics:** distinguish income, expense, refund and transfer records.
- **FR-06 Analytics:** calculate monthly income, gross expense, refunds, net expense and net savings.
- **FR-07 Budget control:** compare budgetable category-month actuals against allocations and classify OK, WARNING or BREACH.
- **FR-08 Dashboard:** provide interactive filtering, trend and category charts, budget tables and transaction search.
- **FR-09 Auditability:** expose row counts, source/clean/rejected reconciliation and data quality results.
- **FR-10 Database:** persist dimensions, facts, budget allocations and alerts in a relational database.

## 3. Non-functional requirements
- The main dashboard must run locally without network access.
- Rebuild and validation must use the Python standard library.
- Financial values must be displayed as INR with two-decimal precision in detail tables.
- Filters must not imply that account or payment-method selection changes category-month budgets.
- The raw source and rejected rows must remain available for lineage and audit review.

## 4. Users
A student/project evaluator reviewing a personal-finance analytics workflow, or an individual reviewing a sample ledger.

## 5. Constraints
The supplied source data is synthetic and represents a single calendar year. Oracle SQL/PLSQL source and Power BI PBIP/TMDL files are provided as platform implementations, but the offline dashboard and SQLite model are the immediately runnable components.
