# GitHub commit plan

Use these commits in order from the root of `Personal-Expense-Tracker-Budget-Dashboard`. Each commit groups related files so the repository history explains how the project was assembled. The commands work in PowerShell, Windows Terminal, Git Bash, and macOS/Linux shells.

Initialise the Git repository once before making the commits:

```bash
git init -b main
```

## 1. Add the project entry points

```bash
git add .gitignore README.md requirements.txt
git commit -m "chore: initialise personal expense tracker project"
```

## 2. Add the source and prepared datasets

```bash
git add data/
git commit -m "data: add raw cleaned and warehouse finance datasets"
```

## 3. Add the Python ETL and SQLite database

```bash
git add src/build_project.py src/query_database.py sql/sqlite_schema.sql sql/sqlite_queries.sql finance_tracker.db
git commit -m "feat(etl): build validated SQLite finance database"
```

## 4. Add the offline dashboard

```bash
git add dashboard/ src/serve_dashboard.py
git commit -m "feat(dashboard): add offline interactive expense dashboard"
```

## 5. Add reports and validation outputs

```bash
git add reports/
git commit -m "feat(analytics): add KPI reports and data validation outputs"
```

## 6. Add Power BI project source and supporting assets

```bash
git add powerbi/
git commit -m "feat(powerbi): include PBIP report and semantic model source"
```

## 7. Add Oracle SQL and PL/SQL implementation

```bash
git add sql/oracle/ plsql/
git commit -m "feat(oracle): add schema analysis SQL and budget PL/SQL"
```

## 8. Add automated tests

```bash
git add tests/
git commit -m "test: add automated finance pipeline validation"
```

## 9. Add documentation and source provenance

```bash
git add docs/ source_reference/
git commit -m "docs: add project guides and source archive provenance"
```

## Push the repository to GitHub

After all nine commits are made, create an empty repository on GitHub. Replace the URL below with your own repository URL, then connect and push: 

```bash
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
git push -u origin main
```

**Alternative:** For a single-commit history, initialise the repository and run `git add .` followed by `git commit -m "chore: publish personal expense tracker project"`, then add the remote and push as above. Do not use the single-commit alternative in addition to the nine-commit sequence. Do not commit passwords, API keys, personal bank statements, or other private financial data. The included datasets are synthetic project data.
