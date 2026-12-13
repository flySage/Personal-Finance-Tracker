# Demonstration Script (5–7 minutes)

1. Open `dashboard/index.html`. Explain that the dashboard is offline and uses the supplied 2025 synthetic ledger.
2. On **Overview**, point out total income, gross expense, refunds, net expense, net savings and budget breaches. Explain that refunds offset spending and transfers are excluded from income/expense measures.
3. Use the month filter to compare January and April. January is the highest net-spend month; April is the lowest. Reset the filter afterwards.
4. On **Expense analysis**, compare category net spend, purchase value by payment method and top merchants. Click the category bar to apply a category filter.
5. On **Budget monitoring**, explain the OK/WARNING/BREACH thresholds and inspect Personal Care, which has the most breaches in the supplied year.
6. On **Transactions**, search for a merchant or transaction ID. Explain that the table is sourced from the accepted fact table and retains category, account and payment method.
7. Briefly show `finance_tracker.db`, `sql/sqlite_schema.sql`, the Oracle SQL and PL/SQL source files, and the PBIP/TMDL source folder.
8. Close by explaining the source-to-clean reconciliation: 852 raw rows = 815 accepted + 37 rejected.
