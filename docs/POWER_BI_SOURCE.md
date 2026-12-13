# Power BI Project Source

The supplied `personal-expense-tracker-main.zip` contains an editable Power BI Project under `powerbi/Expense_Dashboard/`. The report definition and semantic model are retained in this delivery as PBIP/TMDL source; the model CSV files are copied into `powerbi/data/`.

The source TMDL defines a `DataFolder` parameter whose original value is `C:\ExpenseTracker\powerbi\data\`. That is a path from the source repository's author's machine. It is preserved for provenance; it is not a portable relative path. The project therefore includes `powerbi/data/` beside the model files and a note in this document for anyone who later chooses to open/refresh the PBIP in Power BI Desktop.

No Power BI Desktop process was used to create or refresh this rebuilt deliverable. The practical runtime for this submission is `dashboard/index.html`, which reproduces the key financial overview, expense analysis, budget monitoring and transaction-explorer views using local CSV-derived data and a locally bundled chart library. The source archive's Power BI dashboard PDF, workbook and screenshots are retained as supporting artefacts, not represented as screenshots of the new HTML dashboard.
