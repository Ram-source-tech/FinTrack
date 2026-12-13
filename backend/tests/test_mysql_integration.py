"""Optional live MySQL smoke test. Requires a disposable, initialized MySQL 8 database."""
import os
import unittest

RUN_MYSQL = os.getenv("FINTRACK_RUN_MYSQL_TESTS") == "1"


@unittest.skipUnless(RUN_MYSQL, "Set FINTRACK_RUN_MYSQL_TESTS=1 to run live MySQL checks")
class MySQLIntegrationTests(unittest.TestCase):
    def test_mysql_version_and_fintrack_tables(self):
        from sqlalchemy import create_engine, text
        from app.core.config import settings
        engine = create_engine(settings.database_url, pool_pre_ping=True)
        with engine.connect() as connection:
            version = connection.execute(text("SELECT VERSION()")).scalar_one()
            self.assertTrue(str(version).startswith("8."), f"Expected MySQL 8, got {version}")
            tables = {row[0] for row in connection.execute(text("SHOW TABLES"))}
            expected = {"users", "accounts", "categories", "transactions", "budgets",
                        "recurring_transactions", "financial_goals", "payment_methods", "transaction_audit_logs"}
            self.assertTrue(expected.issubset(tables), f"Missing tables: {expected - tables}")
        engine.dispose()


if __name__ == "__main__":
    unittest.main()
