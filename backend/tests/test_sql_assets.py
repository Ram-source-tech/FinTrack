from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[2]


class SQLAssetTests(unittest.TestCase):
    def test_schema_contains_nine_required_tables(self):
        sql = (ROOT / "database" / "schema.sql").read_text(encoding="utf-8")
        required = ["users", "accounts", "categories", "transactions", "budgets",
                    "recurring_transactions", "financial_goals", "payment_methods", "transaction_audit_logs"]
        for table in required:
            self.assertRegex(sql, rf"CREATE TABLE {table}\s*\(")
        self.assertGreaterEqual(len(re.findall(r"CREATE TABLE\s+", sql, re.I)), 9)

    def test_advanced_query_workbook_has_at_least_thirty_numbered_examples(self):
        sql = (ROOT / "database" / "advanced_queries.sql").read_text(encoding="utf-8")
        numbers = re.findall(r"--\s*(\d{2})\.\s", sql)
        self.assertGreaterEqual(len(numbers), 30)

    def test_demo_seed_password_hashes_match_documented_demo_password(self):
        from app.core.security import verify_password
        sql = (ROOT / "database" / "sample_data.sql").read_text(encoding="utf-8")
        hashes = re.findall(r"'((?:scrypt)\$[^']+)'", sql)
        self.assertEqual(len(hashes), 5)
        self.assertTrue(all(verify_password("Demo@12345", value) for value in hashes))

    def test_orm_metadata_contains_relational_tables_and_integrity_constraints(self):
        from app.database.session import Base
        import app.models.entities  # noqa: F401
        self.assertEqual(len(Base.metadata.tables), 9)
        transaction_constraints = {constraint.name for constraint in Base.metadata.tables["transactions"].constraints}
        self.assertIn("uq_transactions_reference", transaction_constraints)
        self.assertIn("chk_transactions_amount", transaction_constraints)
        account_constraints = {constraint.name for constraint in Base.metadata.tables["accounts"].constraints}
        self.assertIn("uq_accounts_user_name", account_constraints)

    def test_mysql_objects_are_present(self):
        db = ROOT / "database"
        self.assertIn("CREATE VIEW", (db / "views.sql").read_text(encoding="utf-8"))
        self.assertIn("CREATE PROCEDURE", (db / "procedures.sql").read_text(encoding="utf-8"))
        self.assertIn("CREATE FUNCTION", (db / "functions.sql").read_text(encoding="utf-8"))
        self.assertIn("CREATE TRIGGER", (db / "triggers.sql").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
