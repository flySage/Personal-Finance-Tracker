# System Architecture

```text
Raw CSVs + curated reference files
              |
              v
     Prepared clean ledger
              |
              v
      Star-schema CSV exports
              |
        +-----+------+
        |            |
        v            v
   SQLite model   Dashboard data.js
        |            |
        v            v
  SQL views/queries  Offline HTML + local Chart.js

Oracle SQL/PLSQL scripts and PBIP/TMDL source are included as platform-specific source implementations.
```

The runnable route has no online dependency: the Python build writes the SQLite database and local JavaScript data payload; the browser dashboard reads the local payload and chart library. The database and dashboard use the same warehouse tables as their data basis.
