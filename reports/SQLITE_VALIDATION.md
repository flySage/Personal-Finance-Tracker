# SQLite Build and Validation Result

The portable local database was built from the warehouse CSV exports using Python's built-in `sqlite3` module. No separate database server was required.

- `PRAGMA foreign_key_check` returned no violations.
- The monthly view matches the supplied Python monthly totals for all 12 months to two decimal places.
- Transaction totals reconcile: income ₹892,957.38; gross expense ₹579,236.35; refunds ₹37,467.92; net expense ₹541,768.43; net savings ₹351,188.95.
- Budget totals: ₹650,400.00 allocated; 70 OK, 40 WARNING and 34 BREACH category-month rows.
- Automated test suite: 7 tests passed.

Rebuild with `python src/build_project.py`. Validate with `python -m unittest discover -s tests -v`.
