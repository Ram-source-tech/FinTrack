# FinTrack Database Design

## Design goals

FinTrack uses MySQL 8.0+ (8.0.18+ recommended for `EXPLAIN ANALYZE`; 8.0.16+ is required for enforced `CHECK` constraints) with InnoDB. The relational model is normalized around independent entities and transaction facts. Monetary columns use `DECIMAL(12,2)`; totals are derived using SQL instead of persisted as duplicated counters.

## Tables and responsibilities

| Table | Purpose | Key relationship |
|---|---|---|
| `users` | Identity, authentication hash, currency and timezone | Root owner for user-specific records |
| `accounts` | Cash/bank/savings/credit accounts and opening balance | Many accounts per user |
| `categories` | Income/expense taxonomy; `user_id IS NULL` means built-in | Shared defaults plus optional user-owned categories |
| `payment_methods` | UPI, cards, cash, net banking, wallets | Shared defaults plus optional user-owned methods |
| `transactions` | Immutable-in-concept income/expense facts with editable description/date | Belongs to one user, account, category and optional method |
| `budgets` | Date-bounded overall or category expense limits | Belongs to one user; optional expense category |
| `recurring_transactions` | Recurrence definition and next due date | Belongs to one user/account/category |
| `financial_goals` | Target and saved amount progress | Belongs to one user |
| `transaction_audit_logs` | JSON before/after snapshots created by triggers | References transaction when it still exists; preserves delete audit rows |

## Normalization and calculated values

- `transactions` stores transaction facts and foreign keys, not category names or account names. These are joined at query time.
- `current_balance`, monthly totals, category totals, budget usage, and goal completion are calculated from source rows.
- `budgets` stores a limit and period. Actual spend is calculated by a date-bounded `LEFT JOIN` so zero-spend budgets remain visible.
- System categories and payment methods are shared rows with a nullable owner (`user_id`). Application queries allow either shared rows or records owned by the current user.
- `reference_code` is unique within a user's transactions to support idempotent imports/integrations.

## Referential integrity

- `users → accounts/categories/payment_methods/budgets/recurring_transactions/financial_goals/transactions`: user-owned children generally cascade on user deletion.
- `transactions → accounts/categories`: `RESTRICT` prevents deleting an account/category still used by ledger facts.
- `transactions → payment_methods`: `SET NULL` preserves a financial transaction if a payment-method record is removed.
- `transaction_audit_logs → transactions/users`: `SET NULL` preserves audit evidence if a referenced entity is deleted.

The API also checks that an account belongs to the authenticated user, that a category is either system-owned or user-owned, and that category type matches the transaction type. Foreign keys alone cannot enforce the same-user relationship across two referenced tables; therefore application validation is required on every write.

## Index strategy

The main access pattern is a user-scoped transaction history with date ordering and optional type/category filtering. The schema includes composite indexes for `(user_id, transaction_date)`, `(user_id, transaction_type, transaction_date)`, `(user_id, category_id, transaction_date)`, account/date, budget periods and due recurring items. The optional `indexes.sql` script adds a covering-style analytics index. Use `EXPLAIN`/`EXPLAIN ANALYZE` with realistic row counts before retaining extra indexes, because every additional index adds write and storage cost.

## Isolation and transactions

Every API query is filtered by `current_user.id`; resource mutations include both the resource ID and owner ID in the lookup predicate. JWT is signed by the backend. Database work is committed only after validation; transaction audit triggers run in the same InnoDB transaction as the source transaction, so a rollback also rolls back the audit insert.

For future money transfers, store paired debit/credit ledger entries (or a dedicated transfer entity) in one SQLAlchemy transaction. Do not update opening balances to represent transfers. `opening_balance` is an initial seed value only.

## SQL objects

- `v_monthly_user_summary`: aggregate income, expenses, savings and transaction count per user/month.
- `v_budget_utilization`: calculates spend and `ON_TRACK`/`WARNING`/`EXCEEDED` status for each budget.
- `sp_monthly_financial_report`: emits monthly totals and a ranked category result set.
- `fn_goal_completion_pct`: safe, capped completion percentage.
- `trg_transactions_after_insert/update/delete`: append JSON audit snapshots.

Run the SQL objects in the order documented in the root README after `schema.sql`.
