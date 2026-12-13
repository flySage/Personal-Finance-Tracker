# Project Synopsis

## Title
Personal Expense Tracker and Budget Dashboard

## Domain
Banking and Finance / Personal Financial Analytics

## Problem statement
Transaction history is difficult to interpret when income, purchases, refunds and internal transfers are mixed in a single ledger. Without consistent categorisation and budget monitoring, users cannot quickly identify spending patterns, category overspending or changes in savings. The project turns a transaction ledger into a cleaned, auditable and queryable analytics model with an interactive dashboard.

## Objectives
1. Clean and validate the transaction ledger while preserving rejected rows for audit.
2. Separate income, expenses, refunds and transfers using explicit business rules.
3. Build a dimensional data model for date, account, category and payment-method analysis.
4. Compare actual net spend with monthly category budgets and classify threshold alerts.
5. Provide a local, offline dashboard for KPI review, category analysis, budget monitoring and transaction search.

## Dataset
The project uses the supplied synthetic INR ledger for 1 January–31 December 2025. It contains 852 raw transaction rows, of which 815 are accepted and 37 are rejected after validation. The budget source has 145 rows before duplicate removal and 144 retained category-month allocations. Five financial accounts are represented.

## Technology
Python standard library for repeatable build and validation, CSV for source/interchange data, SQLite for a portable relational database, HTML/CSS/JavaScript with locally bundled Chart.js for dashboard visualisation, Power BI PBIP/TMDL source for the dimensional semantic model, and Oracle SQL/PLSQL source for the enterprise database implementation.

## Result
The accepted 2025 ledger totals ₹892,957.38 income, ₹579,236.35 gross expenses and ₹37,467.92 refunds. Net expenses are ₹541,768.43 and net savings are ₹351,188.95. The 144 budget category-month records include 34 breaches and 40 warnings.
