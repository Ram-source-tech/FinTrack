import unittest
from fastapi.testclient import TestClient
from app.main import app


class APIContractTests(unittest.TestCase):
    def test_health_endpoint_and_openapi_contract(self):
        client = TestClient(app)
        health = client.get("/health")
        self.assertEqual(health.status_code, 200)
        self.assertEqual(health.json()["status"], "ok")
        openapi = client.get("/openapi.json")
        self.assertEqual(openapi.status_code, 200)
        paths = openapi.json()["paths"]
        required = ["/api/auth/register", "/api/auth/login", "/api/auth/me",
                    "/api/transactions", "/api/dashboard/summary", "/api/dashboard/monthly-trends",
                    "/api/dashboard/category-breakdown", "/api/budgets", "/api/reports/monthly",
                    "/api/reports/category", "/api/reports/custom", "/api/goals",
                    "/api/categories", "/api/recurring-transactions", "/api/reports/period"]
        for path in required:
            self.assertIn(path, paths)


if __name__ == "__main__":
    unittest.main()
