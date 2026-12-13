"""Build the offline SQLite warehouse and browser dashboard data from the supplied CSVs.

No Oracle, Power BI Desktop, third-party Python package, or network connection is used.
"""
from __future__ import annotations

import csv
import json
import sqlite3
from collections import defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
WAREHOUSE = DATA / "warehouse"
DB_PATH = ROOT / "finance_tracker.db"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def number(value: Any, default: float = 0.0) -> float:
    if value is None or str(value).strip() == "":
        return default
    return float(str(value).replace(",", ""))


def nullable(value: Any) -> str | None:
    text = "" if value is None else str(value).strip()
    return text or None


def connect_database() -> sqlite3.Connection:
    if DB_PATH.exists():
        DB_PATH.unlink()
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript((ROOT / "sql" / "sqlite_schema.sql").read_text(encoding="utf-8"))
    return conn


def load_database() -> dict[str, int]:
    conn = connect_database()
    cur = conn.cursor()

    for r in read_csv(WAREHOUSE / "dim_date.csv"):
        cur.execute(
            """INSERT INTO dim_date VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (
                int(r["date_key"]), r["full_date"], int(r["day_of_month"]), r["day_name"],
                r["day_short"], int(r["day_of_week_num"]), r["is_weekend"], int(r["iso_week_num"]),
                r["week_start_date"], int(r["month_num"]), r["month_name"], r["month_short"],
                r["year_month"], r["month_start_date"], int(r["quarter_num"]), int(r["year_num"]),
                r["is_month_end"],
            ),
        )

    for r in read_csv(WAREHOUSE / "dim_account.csv"):
        cur.execute(
            "INSERT INTO dim_account VALUES (?,?,?,?,?,?)",
            (int(r["account_id"]), r["account_name"], nullable(r["bank_name"]), r["account_type"],
             number(r["opening_balance"]), r["is_active"]),
        )

    for r in read_csv(WAREHOUSE / "dim_category.csv"):
        cur.execute(
            "INSERT INTO dim_category VALUES (?,?,?,?)",
            (int(r["category_id"]), r["category_name"], r["category_type"], r["is_budgetable"]),
        )

    for r in read_csv(WAREHOUSE / "dim_payment_method.csv"):
        cur.execute(
            "INSERT INTO dim_payment_method VALUES (?,?)",
            (int(r["payment_method_id"]), r["method_name"]),
        )

    fact_rows = read_csv(WAREHOUSE / "fact_transaction.csv")
    for r in fact_rows:
        cur.execute(
            """INSERT INTO fact_transaction
            (txn_id,txn_datetime,date_key,account_id,category_id,payment_method_id,txn_type,dr_cr,
             amount,net_spend_amount,balance_effect,merchant,description,category_source,original_txn_id,transfer_ref)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (
                r["txn_id"], r["txn_datetime"], int(r["date_key"]), int(r["account_id"]),
                int(r["category_id"]), int(r["payment_method_id"]), r["txn_type"], r["dr_cr"],
                number(r["amount"]), number(r["net_spend_amount"]), number(r["balance_effect"]),
                nullable(r["merchant"]), nullable(r["description"]), nullable(r["category_source"]),
                nullable(r["original_txn_id"]), nullable(r["transfer_ref"]),
            ),
        )

    budget_rows = read_csv(WAREHOUSE / "budget_vs_actual.csv")
    for r in budget_rows:
        month_start = r["year_month"] + "-01"
        cur.execute(
            "INSERT INTO budget VALUES (?,?,?,?)",
            (int(r["budget_id"]), int(r["category_id"]), month_start, number(r["budget_amount"])),
        )
    for r in budget_rows:
        cur.execute(
            """INSERT INTO budget_vs_actual
            VALUES (?,?,?,?,?,?,?,?,?)""",
            (
                int(r["budget_id"]), int(r["date_key"]), r["year_month"], int(r["category_id"]),
                number(r["budget_amount"]), number(r["actual_net_spend"]), number(r["variance_amount"]),
                number(r["utilisation_pct"]), r["budget_status"],
            ),
        )

    for r in read_csv(WAREHOUSE / "budget_alert.csv"):
        cur.execute(
            "INSERT INTO budget_alert VALUES (?,?,?,?,?,?,?,?)",
            (
                int(r["alert_id"]), int(r["date_key"]), int(r["category_id"]), r["alert_level"],
                number(r["utilisation_pct"]), number(r["budget_amount"]), number(r["actual_net_spend"]),
                r["alert_message"],
            ),
        )

    for r in read_csv(DATA / "raw" / "raw_transactions.csv"):
        cur.execute(
            "INSERT INTO raw_transactions VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
            tuple(nullable(r.get(k)) for k in (
                "txn_id", "txn_date", "account", "txn_type", "dr_cr", "amount", "category",
                "merchant", "description", "payment_method", "original_txn_id", "transfer_ref",
            )),
        )

    for r in read_csv(DATA / "clean" / "rejected_records.csv"):
        cur.execute(
            "INSERT INTO rejected_records VALUES (?,?,?,?,?)",
            tuple(nullable(r.get(k)) for k in ("txn_id", "txn_date", "amount", "merchant", "reject_reason")),
        )

    conn.commit()
    counts = {
        "raw_transactions": cur.execute("SELECT COUNT(*) FROM raw_transactions").fetchone()[0],
        "rejected_records": cur.execute("SELECT COUNT(*) FROM rejected_records").fetchone()[0],
        "dim_date": cur.execute("SELECT COUNT(*) FROM dim_date").fetchone()[0],
        "dim_account": cur.execute("SELECT COUNT(*) FROM dim_account").fetchone()[0],
        "dim_category": cur.execute("SELECT COUNT(*) FROM dim_category").fetchone()[0],
        "dim_payment_method": cur.execute("SELECT COUNT(*) FROM dim_payment_method").fetchone()[0],
        "fact_transaction": cur.execute("SELECT COUNT(*) FROM fact_transaction").fetchone()[0],
        "budget": cur.execute("SELECT COUNT(*) FROM budget").fetchone()[0],
        "budget_vs_actual": cur.execute("SELECT COUNT(*) FROM budget_vs_actual").fetchone()[0],
        "budget_alert": cur.execute("SELECT COUNT(*) FROM budget_alert").fetchone()[0],
    }
    conn.close()
    return counts


def load_dashboard_payload() -> dict[str, Any]:
    dates = read_csv(WAREHOUSE / "dim_date.csv")
    accounts = read_csv(WAREHOUSE / "dim_account.csv")
    categories = read_csv(WAREHOUSE / "dim_category.csv")
    methods = read_csv(WAREHOUSE / "dim_payment_method.csv")
    fact = read_csv(WAREHOUSE / "fact_transaction.csv")
    budget = read_csv(WAREHOUSE / "budget_vs_actual.csv")

    cat_map = {int(x["category_id"]): x["category_name"] for x in categories}
    account_map = {int(x["account_id"]): x["account_name"] for x in accounts}
    method_map = {int(x["payment_method_id"]): x["method_name"] for x in methods}

    transactions = []
    for r in fact:
        date_text = r["txn_datetime"]
        transactions.append({
            "id": r["txn_id"],
            "dateTime": date_text,
            "date": date_text[:10],
            "month": date_text[:7],
            "accountId": int(r["account_id"]),
            "account": account_map[int(r["account_id"])],
            "categoryId": int(r["category_id"]),
            "category": cat_map[int(r["category_id"])],
            "paymentId": int(r["payment_method_id"]),
            "payment": method_map[int(r["payment_method_id"])],
            "type": r["txn_type"],
            "drCr": r["dr_cr"],
            "amount": number(r["amount"]),
            "netSpend": number(r["net_spend_amount"]),
            "balanceEffect": number(r["balance_effect"]),
            "merchant": nullable(r["merchant"]) or "(not supplied)",
            "description": nullable(r["description"]) or "",
            "categorySource": nullable(r["category_source"]) or "",
            "originalTxnId": nullable(r["original_txn_id"]) or "",
            "transferRef": nullable(r["transfer_ref"]) or "",
        })

    budgets = []
    for r in budget:
        budgets.append({
            "id": int(r["budget_id"]),
            "month": r["year_month"],
            "categoryId": int(r["category_id"]),
            "category": cat_map[int(r["category_id"])],
            "budget": number(r["budget_amount"]),
            "actual": number(r["actual_net_spend"]),
            "variance": number(r["variance_amount"]),
            "utilisation": number(r["utilisation_pct"]),
            "status": r["budget_status"],
        })

    return {
        "period": "2025-01-01 to 2025-12-31",
        "currency": "INR",
        "months": sorted({r["year_month"] for r in dates}),
        "categories": [
            {"id": int(r["category_id"]), "name": r["category_name"],
             "type": r["category_type"], "budgetable": r["is_budgetable"] == "Y"}
            for r in categories
        ],
        "accounts": [
            {"id": int(r["account_id"]), "name": r["account_name"], "type": r["account_type"],
             "openingBalance": number(r["opening_balance"])}
            for r in accounts
        ],
        "paymentMethods": [
            {"id": int(r["payment_method_id"]), "name": r["method_name"]}
            for r in methods
        ],
        "transactions": transactions,
        "budgets": budgets,
    }


def calculate_kpis(payload: dict[str, Any], counts: dict[str, int]) -> dict[str, Any]:
    tx = payload["transactions"]
    budgets = payload["budgets"]
    expenses = [r for r in tx if r["type"] == "EXPENSE"]
    refunds = [r for r in tx if r["type"] == "REFUND"]
    incomes = [r for r in tx if r["type"] == "INCOME"]
    gross = sum(r["amount"] for r in expenses)
    refund_total = sum(r["amount"] for r in refunds)
    net = gross - refund_total
    income = sum(r["amount"] for r in incomes)
    savings = income - net

    by_category: dict[str, float] = defaultdict(float)
    for r in tx:
        by_category[r["category"]] += r["netSpend"]
    expense_category_values = {k: v for k, v in by_category.items() if v > 0 and k != "Account Transfer"}
    largest_category = max(expense_category_values, key=expense_category_values.get)

    monthly: dict[str, dict[str, float]] = defaultdict(lambda: {"income": 0.0, "gross": 0.0, "refunds": 0.0, "net": 0.0})
    for r in tx:
        m = monthly[r["month"]]
        if r["type"] == "INCOME":
            m["income"] += r["amount"]
        elif r["type"] == "EXPENSE":
            m["gross"] += r["amount"]
        elif r["type"] == "REFUND":
            m["refunds"] += r["amount"]
        m["net"] += r["netSpend"]

    month_values = [(k, v["net"]) for k, v in sorted(monthly.items())]
    budget_total = sum(r["budget"] for r in budgets)
    budget_actual = sum(r["actual"] for r in budgets)
    status_counts = {s: sum(1 for r in budgets if r["status"] == s) for s in ("OK", "WARNING", "BREACH")}

    payment_gross: dict[str, float] = defaultdict(float)
    for r in expenses:
        payment_gross[r["payment"]] += r["amount"]
    top_payment = max(payment_gross, key=payment_gross.get)

    return {
        "period": payload["period"],
        "currency": "INR",
        "raw_transactions": counts["raw_transactions"],
        "accepted_transactions": len(tx),
        "rejected_transactions": counts["rejected_records"],
        "transactions_by_type": {
            "EXPENSE": len(expenses), "REFUND": len(refunds), "INCOME": len(incomes),
            "TRANSFER": sum(1 for r in tx if r["type"] == "TRANSFER"),
        },
        "total_income": round(income, 2),
        "gross_expense": round(gross, 2),
        "total_refunds": round(refund_total, 2),
        "net_expense": round(net, 2),
        "net_savings": round(savings, 2),
        "savings_rate_pct": round(100 * savings / income, 2) if income else 0,
        "annual_budget": round(budget_total, 2),
        "budgeted_actual_spend": round(budget_actual, 2),
        "budgeted_utilisation_pct": round(100 * budget_actual / budget_total, 2) if budget_total else 0,
        "budget_status_counts": status_counts,
        "uncategorised_spend": round(by_category.get("Uncategorised", 0), 2),
        "uncategorised_pct": round(100 * by_category.get("Uncategorised", 0) / net, 2) if net else 0,
        "refund_count": len(refunds),
        "refund_rate_pct": round(100 * refund_total / gross, 2) if gross else 0,
        "average_monthly_net_expense": round(net / len(monthly), 2) if monthly else 0,
        "highest_spend_month": max(month_values, key=lambda x: x[1])[0] if month_values else None,
        "highest_spend_month_amount": round(max((v for _, v in month_values), default=0), 2),
        "lowest_spend_month": min(month_values, key=lambda x: x[1])[0] if month_values else None,
        "lowest_spend_month_amount": round(min((v for _, v in month_values), default=0), 2),
        "largest_category": largest_category,
        "largest_category_amount": round(expense_category_values[largest_category], 2),
        "largest_category_share_pct": round(100 * expense_category_values[largest_category] / net, 2) if net else 0,
        "top_payment_method_by_gross_expense": top_payment,
        "top_payment_method_share_pct": round(100 * payment_gross[top_payment] / gross, 2) if gross else 0,
        "monthly": [
            {"month": m, "income": round(v["income"], 2), "gross_expense": round(v["gross"], 2),
             "refunds": round(v["refunds"], 2), "net_expense": round(v["net"], 2),
             "net_savings": round(v["income"] - v["net"], 2),
             "savings_rate_pct": round(100 * (v["income"] - v["net"]) / v["income"], 2) if v["income"] else 0}
            for m, v in sorted(monthly.items())
        ],
    }


def build_outputs(counts: dict[str, int]) -> dict[str, Any]:
    payload = load_dashboard_payload()
    dashboard_dir = ROOT / "dashboard"
    (dashboard_dir / "data.js").write_text(
        "window.EXPENSE_APP_DATA = " + json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + ";\n",
        encoding="utf-8",
    )
    kpis = calculate_kpis(payload, counts)
    reports_dir = ROOT / "reports"
    reports_dir.mkdir(exist_ok=True)
    (reports_dir / "kpi_summary.json").write_text(json.dumps(kpis, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (reports_dir / "validation_summary.json").write_text(
        json.dumps({"table_counts": counts, "kpis": kpis}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return kpis


def main() -> None:
    counts = load_database()
    kpis = build_outputs(counts)
    print("Personal Expense Tracker build completed")
    print(f"SQLite database: {DB_PATH}")
    print(f"Dashboard: {ROOT / 'dashboard' / 'index.html'}")
    print(f"Transactions: {kpis['accepted_transactions']} accepted / {kpis['raw_transactions']} raw")
    print(f"Net expense: ₹{kpis['net_expense']:,.2f}")
    print(f"Net savings: ₹{kpis['net_savings']:,.2f}")
    print(f"Budget status: {kpis['budget_status_counts']}")


if __name__ == "__main__":
    main()
