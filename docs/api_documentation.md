# FinTrack REST API

Base URL: `http://127.0.0.1:8000/api` · Interactive OpenAPI: `http://127.0.0.1:8000/docs`

In `AUTH_MODE=required`, all endpoints except registration/login and `/health` require `Authorization: Bearer <access_token>`, and data is scoped to the signed-in user. In `AUTH_MODE=anonymous` (the default), data endpoints need no token and use one shared workspace; every visitor can read and modify its records. Anonymous mode disables registration/login and is only suitable for synthetic demo data.

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/auth/register` | Register user; creates a zero-balance main account |
| POST | `/auth/login` | Verify credentials and return JWT |
| GET | `/auth/me` | Authenticated profile |
| GET | `/accounts` | Current user's active accounts |
| GET | `/categories?category_type=expense` | System + current user's categories |
| POST | `/categories` | Create a user-owned income or expense category |
| GET | `/payment-methods` | System + current user's payment methods |
| GET | `/transactions` | Filtered, sorted, paginated ledger |
| POST | `/transactions` | Create transaction; database trigger logs INSERT |
| PUT | `/transactions/{id}` | Update owned transaction; trigger logs UPDATE |
| DELETE | `/transactions/{id}` | Delete owned transaction; trigger logs DELETE |
| GET | `/dashboard/summary` | Month-to-date totals, calculated balance and budget utilization |
| GET | `/dashboard/monthly-trends?months=6` | SQL-generated monthly income/expense/savings time series |
| GET | `/dashboard/category-breakdown` | Current-month expense categories |
| GET | `/budgets` | Budgets with SQL-calculated actual spend and status |
| POST | `/budgets` | Create overall or category budget |
| PUT | `/budgets/{id}` | Update owned budget |
| DELETE | `/budgets/{id}` | Delete owned budget |
| GET | `/reports/monthly?year=2026&month=12` | Monthly totals and category detail |
| GET | `/reports/category?start_date=2026-01-01&end_date=2026-12-31` | Category expense report |
| GET | `/reports/period?granularity=daily&start_date=...&end_date=...` | Daily, weekly, monthly or yearly aggregated report series |
| GET | `/reports/custom?start_date=...&end_date=...&export=csv` | Date-range transaction export (JSON or CSV) |
| GET | `/recurring-transactions` | View recurring payment schedules |
| POST | `/recurring-transactions` | Create a recurring schedule definition |
| GET | `/goals` | Current user's goals and completion percentage |
| POST | `/goals` | Create a goal |
| PUT | `/goals/{id}` | Update a goal |

## Transaction request example

```json
{
  "account_id": 1,
  "category_id": 1,
  "payment_method_id": 2,
  "transaction_type": "expense",
  "amount": "420.50",
  "transaction_date": "2026-12-13",
  "description": "Groceries",
  "reference_code": "GROCERY-2026-12-13-01"
}
```

The API validates amount/date/field shape with Pydantic, then validates that the account belongs to the caller, that category ownership is either shared or caller-owned, that category type matches the transaction type, and that the payment method is visible to the caller. MySQL unique and foreign-key constraints remain the final integrity guard.

## Error conventions

- `401`: missing, invalid or expired JWT in authenticated mode.
- `404`: authentication endpoint called while anonymous mode is enabled, or resource does not exist for the current user.
- `409`: duplicate email or transaction reference conflict.
- `422`: invalid payload, date range, category type, account ownership, or amount.

`/health` is a process liveness endpoint. A successful health response does not prove a live MySQL query succeeded; use a real login/dashboard request to verify database connectivity.
