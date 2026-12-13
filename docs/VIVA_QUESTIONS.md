# Viva Questions and Suggested Answers

**1. What is the purpose of this project?**  
To convert transaction records into a clean and auditable personal-finance model, analyse spending and monitor category-month budgets.

**2. Why is data cleaning necessary?**  
Raw ledgers can contain duplicates, invalid dates, test entries, malformed amounts and inconsistent labels. Cleaning prevents these issues from distorting totals.

**3. How do you prove that rejected rows were not silently lost?**  
The source contains 852 rows; the accepted and rejected outputs contain 815 and 37 rows respectively. The reconciliation is 852 = 815 + 37.

**4. Why are refunds separate from income?**  
A refund reverses some earlier spending. Treating it as income would overstate earnings and savings. It is recorded separately and reduces net spend.

**5. Why are transfers excluded from income and expense?**  
Transfers move money between the user's own accounts. Counting both legs as income/expense would double-count internal movements.

**6. What is the formula for net expense?**  
Net expense = gross expense − refunds.

**7. What is the formula for net savings?**  
Net savings = total income − net expense.

**8. What is a star schema?**  
A dimensional model with a central fact table connected to descriptive dimensions. Here the fact is `FACT_TRANSACTION` and the dimensions are date, account, category and payment method.

**9. What is the grain of the fact table?**  
One row per accepted transaction, identified by `txn_id`.

**10. How is budget utilisation calculated?**  
Actual net spend divided by the monthly category budget, multiplied by 100.

**11. What are the budget status thresholds?**  
OK below 80%, WARNING from 80% to 100%, and BREACH above 100%.

**12. Why does account filtering not change budget totals?**  
The allocations are defined only at category-month grain. There is no account allocation key in the budget table.

**13. Why is an Uncategorised category retained?**  
It preserves spend that lacks a reliable category mapping and makes the data-quality gap measurable.

**14. Why include a SQLite database as well as Oracle source code?**  
SQLite provides an immediately runnable portable relational implementation without a separate database server. Oracle scripts retain the enterprise SQL/PLSQL implementation.

**15. What is the role of PL/SQL?**  
The supplied budget package evaluates category-month budgets, creates alerts and records check results. A transaction trigger rechecks affected budgets and validates refund relationships.
