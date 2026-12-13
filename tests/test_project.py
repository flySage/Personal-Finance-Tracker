from __future__ import annotations

import csv
import json
import sqlite3
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


class ProjectBuildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import build_project
        cls.counts = build_project.load_database()
        cls.kpis = build_project.build_outputs(cls.counts)
        cls.db = ROOT / "finance_tracker.db"

    def query(self, sql, args=()):
        with sqlite3.connect(self.db) as conn:
            return conn.execute(sql, args).fetchall()

    def test_raw_clean_rejected_reconcile(self):
        raw = self.counts["raw_transactions"]
        accepted = self.counts["fact_transaction"]
        rejected = self.counts["rejected_records"]
        self.assertEqual((raw, accepted, rejected), (852, 815, 37))
        self.assertEqual(raw, accepted + rejected)

    def test_star_schema_row_counts(self):
        self.assertEqual(self.counts["dim_date"], 365)
        self.assertEqual(self.counts["dim_account"], 5)
        self.assertEqual(self.counts["dim_category"], 18)
        self.assertEqual(self.counts["dim_payment_method"], 7)
        self.assertEqual(self.counts["fact_transaction"], 815)
        self.assertEqual(self.counts["budget"], 144)
        self.assertEqual(self.counts["budget_vs_actual"], 144)
        self.assertEqual(self.counts["budget_alert"], 74)

    def test_financial_totals(self):
        self.assertAlmostEqual(self.kpis["total_income"], 892957.38, places=2)
        self.assertAlmostEqual(self.kpis["gross_expense"], 579236.35, places=2)
        self.assertAlmostEqual(self.kpis["total_refunds"], 37467.92, places=2)
        self.assertAlmostEqual(self.kpis["net_expense"], 541768.43, places=2)
        self.assertAlmostEqual(self.kpis["net_savings"], 351188.95, places=2)

    def test_budget_statuses(self):
        self.assertEqual(self.kpis["budget_status_counts"], {"OK": 70, "WARNING": 40, "BREACH": 34})
        total = self.query("SELECT ROUND(SUM(budget_amount),2) FROM budget")[0][0]
        self.assertAlmostEqual(total, 650400.0, places=2)

    def test_monthly_reconciliation_matches_source_export(self):
        src = ROOT / "data" / "warehouse" / "python_monthly_totals.csv"
        with src.open(newline="", encoding="utf-8-sig") as f:
            source = {r["month"]: r for r in csv.DictReader(f)}
        actual = {r[0]: r for r in self.query("SELECT year_month, txn_count, total_income, gross_expense, total_refunds, net_expense, net_savings FROM v_monthly_summary")}
        self.assertEqual(set(source), set(actual))
        for month, row in source.items():
            got = actual[month]
            self.assertEqual(int(row["txn_count"]), got[1])
            for i, field in enumerate(("total_income", "total_expense", "total_refunds", "net_expense", "net_savings"), start=2):
                self.assertAlmostEqual(float(row[field]), float(got[i]), places=2, msg=f"{month} {field}")

    def test_foreign_keys_and_dashboard_payload(self):
        self.assertEqual(self.query("PRAGMA foreign_key_check"), [])
        js = (ROOT / "dashboard" / "data.js").read_text(encoding="utf-8")
        payload = json.loads(js.removeprefix("window.EXPENSE_APP_DATA = ").rstrip().removesuffix(";"))
        self.assertEqual(len(payload["transactions"]), 815)
        self.assertEqual(len(payload["budgets"]), 144)
        self.assertEqual(payload["period"], "2025-01-01 to 2025-12-31")

    def test_dashboard_is_offline_bundled(self):
        html = (ROOT / "dashboard" / "index.html").read_text(encoding="utf-8")
        self.assertIn('src="chart.umd.js"', html)
        self.assertIn('src="data.js"', html)
        self.assertNotIn("https://cdn.jsdelivr.net", html)
        self.assertTrue((ROOT / "dashboard" / "chart.umd.js").exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
