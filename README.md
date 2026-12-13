# Personal Expense Tracker and Budget Dashboard

**Project 09 · Banking and Finance · Offline analytics edition**

This is a rebuilt project using the 2025 INR transaction data, cleaned tables, star-schema exports, Power BI project source and Oracle/PLSQL scripts from the ZIP archives supplied for the task. The main dashboard is an offline browser application. It does not need Power BI Desktop, Oracle SQL Developer, Oracle Database, Excel, a cloud workspace or an internet connection.

## Run the dashboard

1. Extract this project folder.
2. Open `dashboard/index.html` in Chrome, Edge or Firefox.
3. Use the tabs and filters to explore Financial Overview, Expense Analysis, Budget Monitoring and Transactions.

The dashboard loads its chart library and data from local files in the same folder. It can be opened directly; no local server is required. As an alternative, run `python src/serve_dashboard.py` to start a local-only web server and open the dashboard automatically.

## Rebuild the database and dashboard data

Python 3.10 or newer is sufficient. The build uses only the Python standard library.

```bash
python src/build_project.py
```

This rebuilds `finance_tracker.db`, `dashboard/data.js` and the KPI/validation JSON files in `reports/` from the included CSV source files. To run the automated checks:

```bash
python -m unittest discover -s tests -v
```

To start the dashboard with the optional local server:

```bash
python src/serve_dashboard.py
```

To print the database summary and key queries:

```bash
python src/query_database.py
```

## What is included

| Area | Deliverable |
|---|---|
| Offline dashboard | `dashboard/index.html`, local Chart.js library and bundled data |
| Python | Standard-library ETL/build script, validation and database query utility |
| Database | Ready-to-query `finance_tracker.db` SQLite database and SQL schema/queries |
| Source data | Raw transactions, accounts and budgets; cleaned/categorised transactions; rejected rows; reference mappings |
| Warehouse | Date, account, category and payment dimensions; transaction fact; budget-vs-actual and alert tables |
| Power BI source | Editable PBIP/TMDL report and semantic model from the supplied archive, plus its CSV model data and PDF/screenshots |
| Oracle | Oracle DDL/load/views/analysis SQL files from the supplied archive |
| PL/SQL | Budget-check package, transaction trigger, execution script and test scenarios |
| Documentation | Synopsis, SRS, report, dictionary, star schema, demo script, viva questions and GitHub commit guide |

## Dashboard pages

**Overview** presents income, gross expenses, refunds, net expenses, savings, monthly trends, category split and budget comparisons.

**Expense analysis** compares categories, payment methods and merchants, and shows spending by weekday.

**Budget monitoring** displays allocations, actual spend, remaining budget, warning/breach counts and category-month detail. It keeps the correct scope: budgets are defined by category and month, not by account or payment method.

**Transactions** provides a searchable and paginated view of the 815 accepted ledger rows.

## Data and business rules

- Source period: 1 January 2025 to 31 December 2025; currency is INR.
- The raw file contains 852 rows. The checked-in cleaned fact contains 815 accepted transactions and 37 rejected rows.
- Transaction types are kept distinct: `INCOME`, `EXPENSE`, `REFUND` and `TRANSFER`.
- Transfers between the user's own accounts are excluded from income, expense and savings KPIs.
- Refunds are not classified as income. They reduce net spend in the month the refund is received.
- Net expense = gross expense − refunds.
- Net savings = income − net expense.
- Categories with missing mappings are retained as `Uncategorised`; they are not silently discarded.
- The budget table covers 12 budgetable expense categories over 12 months (144 category-month rows).
- Budget status is `OK` below 80% utilisation, `WARNING` from 80% to 100%, and `BREACH` above 100%.

## Current headline results

| Metric | Result |
|---|---:|
| Accepted transactions | 815 |
| Total income | ₹892,957.38 |
| Gross expenses | ₹579,236.35 |
| Refunds | ₹37,467.92 |
| Net expenses | ₹541,768.43 |
| Net savings | ₹351,188.95 |
| Savings rate | 39.33% |
| Annual allocated budget | ₹650,400.00 |
| Budget breaches / warnings | 34 / 40 |

The source data is synthetic test data supplied inside the ZIP archives. It should not be represented as genuine bank statements or actual personal financial records.

## Power BI and Oracle files

The editable Power BI PBIP/TMDL source is retained under `powerbi/Expense_Dashboard/`. Its source archive used a `DataFolder` parameter pointing to `C:\ExpenseTracker\powerbi\data\`; that path is documented in `docs/POWER_BI_SOURCE.md`. It is included as the native semantic-model/report source, but it is not required to run or demonstrate the offline dashboard.

Oracle SQL and PL/SQL files are included as the database-platform implementation. They have not been executed as part of this rebuild because no Oracle runtime is required for the offline deliverable. The included SQLite database provides the immediately runnable local relational model.

## Project map

```text
Personal-Expense-Tracker-Budget-Dashboard/
├── dashboard/                 # Offline interactive browser dashboard
├── data/                      # Raw, cleaned, reference and warehouse CSVs
├── docs/                      # Project documentation and presentation material
├── plsql/                     # Budget package, trigger and tests
├── powerbi/                   # PBIP/TMDL source and source-archive evidence
├── reports/                   # KPI summary, validation and analysis
├── source_reference/          # Source archive provenance and separate 2026 reference set
├── sql/                       # SQLite schema/queries and Oracle SQL source
├── src/                       # Python build and query scripts
├── tests/                     # Standard-library test suite
├── requirements.txt           # Optional Python package requirements
└── finance_tracker.db         # Built SQLite database
```

## Source archive handling

See `source_reference/ARCHIVE_USAGE.md`. Suggested grouped Git commits and push commands are in `docs/GITHUB_COMMIT_MESSAGES.md`. The richer 2025 ledger archive is used as the financial data source. The other ZIP contains a separate synthetic 2026 ledger and a useful three-page dashboard pattern; the two datasets were not merged because they represent different test periods and separate source models.
