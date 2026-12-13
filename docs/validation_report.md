# Build Validation Report

Validation was performed in the artifact build environment on **13 December 2026**.

| Check | Result | Evidence / limitation |
|---|---|---|
| Python syntax compilation | **Passed** | `python -m compileall -q backend/app backend/migrations backend/tests` |
| Backend import / ORM metadata | **Passed** | FastAPI app imports; SQLAlchemy metadata registers all nine required tables |
| FastAPI health smoke test | **Passed** | `GET /health` returned HTTP 200 |
| OpenAPI generation | **Passed** | `/openapi.json` returned HTTP 200 and exposed 21 paths covering authentication, accounts, transactions, dashboard, budgets, reports, goals, categories and recurring schedules |
| Python automated tests | **Passed** | `PYTHONPATH=backend pytest -q backend/tests`: **9 passed, 2 skipped** (live MySQL checks are opt-in) |
| Demo credential hash verification | **Passed** | All five salted scrypt hashes in `sample_data.sql` verify against `Demo@12345` |
| TypeScript/TSX syntax transpilation | **Passed** | Global TypeScript transpiled all frontend `.ts`/`.tsx` source modules with zero syntax diagnostics |
| Frontend dependency install | **Blocked** | `npm install` timed out because the package registry was unreachable from this environment |
| Full frontend type-check / Vite production build | **Not run** | React, Vite, Recharts and Lucide packages could not be installed; global TypeScript was used only for syntax transpilation |
| MySQL connection / DDL / stored procedures / triggers | **Not run** | No MySQL client/server or Docker executable is installed in the environment |
| ZIP archive integrity | **Verified after package assembly** | `unzip -t` completed successfully and the final archive is non-empty |

## Interpretation

The Python code, backend route contract, OpenAPI generation, demo password hashes, test suite and frontend source syntax were checked. The application was **not** end-to-end tested against MySQL in this environment, and the React app was **not** run through a full Vite production build because its dependencies could not be fetched. Run the README setup on Windows 11 with MySQL 8.0.18+ and a working npm connection before claiming live database or browser-build verification.
