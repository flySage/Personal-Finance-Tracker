"""Print selected analytics from the bundled SQLite database."""
from pathlib import Path
import sqlite3

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "finance_tracker.db"


def main() -> None:
    if not DB.exists():
        raise SystemExit("Database not found. Run: python src/build_project.py")
    with sqlite3.connect(DB) as conn:
        conn.row_factory = sqlite3.Row
        print("MONTHLY SUMMARY")
        for row in conn.execute("SELECT * FROM v_monthly_summary ORDER BY year_month"):
            print(f"{row['year_month']} | income ₹{row['total_income']:,.2f} | net expense ₹{row['net_expense']:,.2f} | savings ₹{row['net_savings']:,.2f}")
        print("\nBUDGET STATUS")
        for row in conn.execute("SELECT budget_status, COUNT(*) AS n FROM budget_vs_actual GROUP BY budget_status ORDER BY budget_status"):
            print(f"{row['budget_status']}: {row['n']}")
        print("\nTOP 5 CATEGORIES")
        for row in conn.execute("SELECT category_name, ROUND(net_spend,2) AS net_spend FROM v_category_spend WHERE net_spend>0 ORDER BY net_spend DESC LIMIT 5"):
            print(f"{row['category_name']}: ₹{row['net_spend']:,.2f}")


if __name__ == "__main__":
    main()
