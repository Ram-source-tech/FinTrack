# FinTrack — Personal Finance & Expense Analytics System

FinTrack is a portfolio-ready, MySQL-first personal finance application. It combines a relational financial ledger, SQL-powered analytics, a FastAPI REST API, and a responsive React dashboard. The database is the core of the project: balances, spending summaries, category rankings, budget utilization and reports are derived from MySQL queries rather than duplicated application-side totals.

> **Database requirement:** MySQL 8.0.18+ is recommended (for enforced `CHECK` constraints and the included `EXPLAIN ANALYZE` example; MySQL 8.0.16+ enforces `CHECK`). SQLite, MongoDB, Firebase and other databases are not supported.

## Highlights

- Optional multi-user registration/login using salted `scrypt` password hashes and signed HS256 JWTs.
- Configurable shared anonymous workspace for public demos; all visitors share and can change its data.
- MySQL InnoDB schema with nine normalized tables, PK/FK relationships, unique and check constraints, timestamps and composite indexes.
- Transaction CRUD with account/category/payment-method ownership validation and audit triggers.
- SQL-powered dashboard summaries, monthly trend CTE, category breakdown, budget utilization and date-range reports.
- Budgets, createable category taxonomy, recurring payment schedules and savings goals.
- 36 advanced SQL examples including all join types, nested/correlated subqueries, grouping, CTEs, window functions, views, stored routines, triggers, transaction semantics and `EXPLAIN`.
- Premium dark/light responsive React UI, charts, toast feedback, empty states, loading states, pagination and CSV export.
- Alembic migration scaffold and automated unit/optional MySQL integration tests.

## Technology stack

| Layer | Technology |
|---|---|
| Frontend | React 18, Vite, TypeScript, Tailwind CSS, Recharts, Lucide React |
| Backend | Python 3.11+, FastAPI, SQLAlchemy 2, Pydantic 2, Alembic, PyMySQL |
| Database | MySQL 8.0+ / InnoDB |
| Auth | scrypt (stdlib) + HMAC-SHA256 JWT (stdlib) |
| Testing | pytest, FastAPI TestClient, optional MySQL integration tests |

## Architecture

```mermaid
flowchart LR
    UI[React + TypeScript UI] -->|JSON / optional JWT| API[FastAPI REST API]
    API --> ORM[SQLAlchemy ORM]
    API --> SQL[MySQL analytical SQL]
    ORM --> DB[(MySQL 8 / InnoDB)]
    SQL --> DB
    DB -->|Triggers / Views / Routines| DB
```

In authenticated mode, financial API requests are scoped to the signed-in user's ID. The backend checks account ownership, category visibility and transaction/category type compatibility before writing. Database foreign keys and unique/check constraints are a second integrity layer. Built-in categories/payment methods are shared rows where `user_id IS NULL`. In anonymous mode, every visitor shares one workspace; do not use it for real financial records or expose it as a private finance app.

## Project structure

```text
FinTrack/
├── backend/
│   ├── app/
│   │   ├── api/routes.py
│   │   ├── core/                 # settings, JWT, password hashing, auth dependency
│   │   ├── database/             # SQLAlchemy engine/session/base
│   │   ├── models/               # nine ORM entities
│   │   ├── schemas/              # Pydantic request/response validation
│   │   ├── services/             # ownership and business validation
│   │   └── main.py
│   ├── migrations/               # Alembic environment + initial migration
│   ├── tests/
│   └── requirements.txt
├── frontend/
│   ├── src/components/           # sidebar, topbar, modal, cards
│   ├── src/pages/                # dashboard, ledger, budgets, goals, reports...
│   ├── src/services/api.ts
│   └── package.json
├── database/
│   ├── schema.sql
│   ├── sample_data.sql
│   ├── advanced_queries.sql
│   ├── views.sql
│   ├── procedures.sql
│   ├── functions.sql
│   ├── triggers.sql
│   └── indexes.sql
├── docs/                         # DB design, ERD, SQL and API docs
├── screenshots/
├── .env.example
└── README.md
```

## 1. Install MySQL on Windows 11

1. Download **MySQL Installer for Windows** from the official MySQL download page: <https://dev.mysql.com/downloads/installer/>.
2. Run the installer and select **Server only** or **Developer Default**. Server only is sufficient for FinTrack; Developer Default also installs MySQL Workbench.
3. Configure a standalone MySQL Server 8.0 instance. Keep the default port `3306`, choose a strong root password, and configure the service to start with Windows.
4. Finish installation, open MySQL Workbench or **MySQL 8.0 Command Line Client**, and verify the server is running:

   ```sql
   SELECT VERSION();
   SHOW VARIABLES LIKE 'default_storage_engine';
   ```

   The version should be MySQL 8.0.16 or later and the storage engine should be InnoDB.
5. Open PowerShell in the FinTrack project root. Confirm the MySQL client is on PATH:

   ```powershell
   mysql --version
   ```

   If the command is not found, add the MySQL `bin` folder (commonly `C:\Program Files\MySQL\MySQL Server 8.0\bin`) to the Windows PATH, reopen PowerShell, and retry.

### Create the database and application user

The canonical schema script creates the `fintrack` database and its tables. **Warning:** `schema.sql` drops and recreates the FinTrack tables, so it permanently removes existing FinTrack data. Run it only for a fresh setup or disposable database. Run it as the MySQL root/admin account:

```powershell
Get-Content .\database\schema.sql -Raw | mysql -u root -p
```

Then create an application account in MySQL (replace the password with your own):

```sql
CREATE USER IF NOT EXISTS 'fintrack_app'@'localhost' IDENTIFIED BY 'Use-A-Strong-Local-Password';
CREATE USER IF NOT EXISTS 'fintrack_app'@'127.0.0.1' IDENTIFIED BY 'Use-A-Strong-Local-Password';
GRANT ALL PRIVILEGES ON fintrack.* TO 'fintrack_app'@'localhost';
GRANT ALL PRIVILEGES ON fintrack.* TO 'fintrack_app'@'127.0.0.1';
FLUSH PRIVILEGES;
```

Run the remaining database scripts in this order. You can paste the commands one at a time in PowerShell; MySQL will prompt for the application user's password:

```powershell
Get-Content .\database\views.sql -Raw | mysql -u fintrack_app -p fintrack
Get-Content .\database\functions.sql -Raw | mysql -u fintrack_app -p fintrack
Get-Content .\database\procedures.sql -Raw | mysql -u fintrack_app -p fintrack
Get-Content .\database\triggers.sql -Raw | mysql -u fintrack_app -p fintrack
Get-Content .\database\indexes.sql -Raw | mysql -u fintrack_app -p fintrack
Get-Content .\database\sample_data.sql -Raw | mysql -u fintrack_app -p fintrack
```

`sample_data.sql` adds five synthetic demo users, 240 monthly transactions spanning 12 months, accounts, budgets, recurring schedules and goals. It does not use real personal financial data. Run the seed once on a clean schema; it uses fixed demo IDs and is not an idempotent repeatable seed.

## 2. Demo login credentials

All five demo users share the same demo password; each has a different scrypt salt in the seed data.

| Demo user | Email | Password |
|---|---|---|
| Aarav | `aarav@fintrack.demo` | `Demo@12345` |
| Mira | `mira@fintrack.demo` | `Demo@12345` |
| Dev | `dev@fintrack.demo` | `Demo@12345` |
| Isha | `isha@fintrack.demo` | `Demo@12345` |
| Kabir | `kabir@fintrack.demo` | `Demo@12345` |

These are public demo credentials. Do not reuse the demo password or seeded account in a real environment.

## 3. Backend setup (PowerShell)

Open a new PowerShell terminal:

```powershell
cd .\backend
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item ..\.env.example .\.env
```

Edit `backend\.env` and set `DATABASE_URL`, `JWT_SECRET_KEY`, and `AUTH_MODE`. Use `AUTH_MODE=anonymous` for the shared no-login demo, or `AUTH_MODE=required` for per-user sign-in:

```dotenv
DATABASE_URL=mysql+pymysql://fintrack_app:Use-A-Strong-Local-Password@127.0.0.1:3306/fintrack?charset=utf8mb4
JWT_SECRET_KEY=replace-this-with-a-long-random-secret-value
AUTH_MODE=anonymous
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
```

If PowerShell blocks virtual-environment activation for the current terminal, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Start the API:

```powershell
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Verify `http://127.0.0.1:8000/health` and open the interactive API docs at `http://127.0.0.1:8000/docs`.

### Alembic migrations

The included initial Alembic revision creates the ORM-managed tables. The SQL scripts above remain the canonical complete database setup because they add the extra MySQL views, routines, triggers and performance-specific indexes.

```powershell
cd .\backend
alembic upgrade head
```

Run migrations against a disposable or backed-up database, not a production database without a migration review.

## 4. Frontend setup (PowerShell)

Open another PowerShell terminal in the project root:

```powershell
cd .\frontend
Copy-Item ..\.env.example .\.env.local
# .env.local must contain: VITE_API_BASE_URL=http://127.0.0.1:8000/api
npm install
npm run dev
```

Open <http://localhost:5173>. In anonymous mode, the app opens directly into a shared workspace and creates its workspace user on the first API request. MySQL and the schema must be available first. Set `VITE_AUTH_MODE=required` in `frontend/.env.local` to show the sign-in screen; the backend must also use `AUTH_MODE=required`.

### Local fake-data demo (no database required)

To preview the frontend without connecting to MySQL, open <http://localhost:5173/?demo=true>. FinTrack will use synthetic sample data stored only in that browser's local storage; edits stay in the browser and are not sent to the backend or shared with other visitors. The demo mode is opt-in and does not change production behavior. The API health endpoint can still run independently at <http://127.0.0.1:8000/health>.

For a production frontend bundle:

```powershell
npm run build
npm run preview
```

### Public demo: Vercel frontend + Railway API/MySQL

The repository includes `vercel.json` for the frontend and `backend/Dockerfile` for the API. Deploy the backend from this repository with Railway's service root directory set to `backend`; add a Railway MySQL service and configure these variables in Railway's private service settings:

```dotenv
DATABASE_URL=mysql+pymysql://<user>:<password>@<private-host>:<port>/fintrack?charset=utf8mb4
AUTH_MODE=anonymous
ANONYMOUS_USER_EMAIL=shared@fintrack.example.com
CORS_ORIGINS=https://<your-vercel-domain>
```

Initialize a **new, empty** MySQL database with `database/schema.sql`, then apply `views.sql`, `functions.sql`, `procedures.sql`, `triggers.sql`, `indexes.sql`, and optionally `sample_data.sql` in that order. `schema.sql` drops and recreates FinTrack tables; never run it on a database containing data you need.

Deploy the frontend from the repository root to Vercel, then configure these Vercel environment variables and redeploy:

```dotenv
VITE_API_BASE_URL=https://<your-railway-api-domain>/api
VITE_AUTH_MODE=anonymous
```

Update Railway's `CORS_ORIGINS` to the exact Vercel site origin. Keep database credentials only in Railway's private variables; do not put them in Vercel frontend variables or source control. The public anonymous workspace is shared and editable by all visitors, so use synthetic demo data only.

## 5. API documentation

The REST endpoint list, methods, payload contract, authentication behavior and error codes are documented in [`docs/api_documentation.md`](docs/api_documentation.md). FastAPI also generates interactive OpenAPI documentation at `/docs`.

## 6. SQL concepts demonstrated

`database/advanced_queries.sql` contains 36 meaningful, schema-backed examples: `INNER JOIN`, `LEFT JOIN`, `RIGHT JOIN`, multi-table joins, nested and correlated subqueries, `GROUP BY`, `HAVING`, CTEs, `RANK`, `DENSE_RANK`, `SUM() OVER()`, `CASE`, conditional aggregation, views, stored procedure/function calls, trigger audit history, date functions, aggregates, `LIMIT/OFFSET`, and `EXPLAIN`.

Other SQL artifacts:

- `views.sql`: `v_monthly_user_summary`, `v_budget_utilization`.
- `procedures.sql`: `sp_monthly_financial_report`.
- `functions.sql`: `fn_goal_completion_pct`.
- `triggers.sql`: transaction insert/update/delete audit triggers.
- `indexes.sql`: composite analytics indexes plus an `EXPLAIN ANALYZE` example.

## 7. Testing and validation

From `backend` with the virtual environment active:

```powershell
pytest -q
```

The default tests validate password hashing, JWT signing, SQL artifact coverage, FastAPI health and OpenAPI contracts. Live MySQL integration tests are opt-in. They check MySQL 8/schema availability and exercise registration, profile access, transaction CRUD, duplicate-reference validation, budget/goal CRUD, invalid category rejection and cross-user data isolation. To run them, set `DATABASE_URL` to a disposable MySQL 8 test database with the FinTrack schema and seed rows, then set:

```powershell
$env:FINTRACK_RUN_MYSQL_TESTS="1"
$env:AUTH_MODE="required"
pytest -q
```

The integration checks verify the MySQL server version and required schema tables. Do not point integration tests at a production database. The test runtime should use an isolated database because registration/CRUD tests create records and do not automatically clean all generated test users.

### What was validated in the package build

See `docs/validation_report.md` for the exact checks executed in the packaging environment, including the unavailable MySQL server and dependency-network limitations. No live MySQL test is claimed by this package build.

## 8. Screenshots

These runtime captures were taken from the local frontend in `?demo=true` mode. All displayed financial data is synthetic and stored only in the browser.

<details>
<summary>Dashboard</summary>
<img src="screenshots/dashboard.png" alt="FinTrack dashboard with sample balances, cash-flow charts, category spending and budget progress" width="1000">
</details>

<details>
<summary>Transactions</summary>
<img src="screenshots/transactions.png" alt="FinTrack transaction ledger with sample records" width="1000">
</details>

<details>
<summary>Categories</summary>
<img src="screenshots/categories.png" alt="FinTrack expense and income categories" width="1000">
</details>

<details>
<summary>Budgets</summary>
<img src="screenshots/budgets.png" alt="FinTrack budgets with spending progress" width="1000">
</details>

<details>
<summary>Reports</summary>
<img src="screenshots/reports.png" alt="FinTrack financial report with income, expenses and category analysis" width="1000">
</details>

<details>
<summary>Recurring payments</summary>
<img src="screenshots/recurring-payments.png" alt="FinTrack recurring payment summary" width="800">
<img src="screenshots/recurring-payments-list.png" alt="FinTrack recurring schedule register" width="800">
</details>

<details>
<summary>Savings goals</summary>
<img src="screenshots/savings-goals.png" alt="FinTrack savings goals and progress" width="1000">
</details>

<details>
<summary>Settings</summary>
<img src="screenshots/settings.png" alt="FinTrack shared demo profile settings" width="800">
<img src="screenshots/settings-security.png" alt="FinTrack demo security and data settings" width="800">
</details>

## 9. Security and deployment notes

- Anonymous mode is deliberately unauthenticated: every visitor can read, add, edit, and delete records in the same workspace. Use only synthetic demo data. For private financial data, set `AUTH_MODE=required` and `VITE_AUTH_MODE=required`.
- Vercel hosts the frontend only. Configure `VITE_API_BASE_URL` to point to a separately hosted FastAPI API and configure its `DATABASE_URL`, `AUTH_MODE`, and `CORS_ORIGINS` in that host's private environment settings. Do not put database credentials in frontend variables or source control.
- Change `JWT_SECRET_KEY`, the MySQL application password and demo credentials before exposing a deployment.
- Serve behind HTTPS and restrict CORS to the real frontend origin.
- Use a least-privilege MySQL account in production; separate schema migration permissions from runtime DML permissions.
- Add rate limiting, account lockout/abuse controls, CSRF review if cookie auth is introduced, and centralized audit/operational logging before production use.
- The demo seed password is intended only for local portfolio demonstration.
- Recurring transaction rows are schedule definitions; this release lists schedules but does not automatically materialize ledger entries. A production scheduler should add an idempotency key and execution history before generating transactions.

## License

Educational portfolio project. Add a license file if you intend to publish or redistribute it.
