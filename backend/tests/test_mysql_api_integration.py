"""Live MySQL API CRUD/auth/isolation tests; run only against a disposable FinTrack database."""
import os
import unittest
from datetime import date
from uuid import uuid4
from fastapi.testclient import TestClient

RUN_MYSQL = os.getenv("FINTRACK_RUN_MYSQL_TESTS") == "1"


@unittest.skipUnless(RUN_MYSQL, "Set FINTRACK_RUN_MYSQL_TESTS=1 to run live MySQL API tests")
class MySQLAPIIntegrationTests(unittest.TestCase):
    def test_auth_crud_and_user_data_isolation(self):
        from app.main import app
        client = TestClient(app)
        unique = uuid4().hex[:10]
        password = "Integration-Test-123"

        first = client.post("/api/auth/register", json={
            "full_name": "Integration Owner", "email": f"owner-{unique}@fintrack.test",
            "password": password, "currency": "INR"})
        self.assertEqual(first.status_code, 201, first.text)
        token_one = first.json()["access_token"]
        headers_one = {"Authorization": f"Bearer {token_one}"}
        profile = client.get("/api/auth/me", headers=headers_one)
        self.assertEqual(profile.status_code, 200)

        second = client.post("/api/auth/register", json={
            "full_name": "Integration Other", "email": f"other-{unique}@fintrack.test",
            "password": password, "currency": "INR"})
        self.assertEqual(second.status_code, 201, second.text)
        headers_two = {"Authorization": f"Bearer {second.json()['access_token']}"}

        account = client.get("/api/accounts", headers=headers_one).json()[0]
        categories = client.get("/api/categories?category_type=expense", headers=headers_one).json()
        food = next(item for item in categories if item["name"] == "Food")
        payload = {"account_id": account["id"], "category_id": food["id"],
                   "payment_method_id": None, "transaction_type": "expense", "amount": "125.50",
                   "transaction_date": date.today().isoformat(), "description": "Integration test entry",
                   "reference_code": f"INTEGRATION-{unique}"}
        created = client.post("/api/transactions", json=payload, headers=headers_one)
        self.assertEqual(created.status_code, 201, created.text)
        transaction_id = created.json()["id"]

        # Cross-user read isolation and mutation isolation.
        other_list = client.get("/api/transactions", headers=headers_two)
        self.assertEqual(other_list.status_code, 200)
        self.assertEqual(other_list.json()["total"], 0)
        forbidden_update = client.put(f"/api/transactions/{transaction_id}", json=payload, headers=headers_two)
        self.assertEqual(forbidden_update.status_code, 404)

        # Owner can update/delete, and duplicate reference codes are rejected.
        updated_payload = {**payload, "amount": "150.00", "description": "Updated integration entry"}
        self.assertEqual(client.put(f"/api/transactions/{transaction_id}", json=updated_payload, headers=headers_one).status_code, 200)
        duplicate = client.post("/api/transactions", json=updated_payload, headers=headers_one)
        self.assertEqual(duplicate.status_code, 409)
        self.assertEqual(client.delete(f"/api/transactions/{transaction_id}", headers=headers_one).status_code, 200)

        # Budget and goal create/update/delete paths use the authenticated user's ID.
        first_day = date.today().replace(day=1)
        last_day = date(date.today().year + (date.today().month == 12), 1 if date.today().month == 12 else date.today().month + 1, 1)
        from datetime import timedelta
        last_day = last_day - timedelta(days=1)
        budget_payload = {"category_id": food["id"], "period_start": first_day.isoformat(),
                          "period_end": last_day.isoformat(), "amount": "5000.00", "alert_threshold": "80.00"}
        budget = client.post("/api/budgets", json=budget_payload, headers=headers_one)
        self.assertEqual(budget.status_code, 201, budget.text)
        budget_id = budget.json()["id"]
        self.assertEqual(client.put(f"/api/budgets/{budget_id}", json={**budget_payload,"amount":"5500.00"}, headers=headers_one).status_code, 200)
        self.assertEqual(client.delete(f"/api/budgets/{budget_id}", headers=headers_one).status_code, 200)

        goal_payload = {"name":"Integration Goal","target_amount":"10000.00","saved_amount":"250.00","status":"active"}
        goal = client.post("/api/goals", json=goal_payload, headers=headers_one)
        self.assertEqual(goal.status_code, 201, goal.text)
        goal_id = goal.json()["id"]
        self.assertEqual(client.put(f"/api/goals/{goal_id}", json={**goal_payload,"saved_amount":"500.00"}, headers=headers_one).status_code, 200)

        # A mismatched category type is rejected before any transaction reaches MySQL.
        incomes = client.get("/api/categories?category_type=income", headers=headers_one).json()
        bad_payload = {**payload, "category_id": incomes[0]["id"], "reference_code": f"BAD-{unique}"}
        self.assertEqual(client.post("/api/transactions", json=bad_payload, headers=headers_one).status_code, 422)


if __name__ == "__main__":
    unittest.main()
