-- Explicit index review / optional performance indexes.
USE fintrack;
-- Most dashboard reads are scoped by user and date. This covering-style index helps monthly scans.
CREATE INDEX idx_tx_user_type_category_date_amount ON transactions(user_id, transaction_type, category_id, transaction_date, amount);
CREATE INDEX idx_budget_period_lookup ON budgets(user_id, period_start, period_end, category_id);
CREATE INDEX idx_recurring_due_active ON recurring_transactions(is_active, next_due_date, user_id);

-- Inspect a representative monthly expense query. Compare EXPLAIN before/after adding the indexes.
EXPLAIN ANALYZE
SELECT category_id, SUM(amount) AS total_expense
FROM transactions
WHERE user_id = 1 AND transaction_type = 'expense'
  AND transaction_date >= '2026-01-01' AND transaction_date < '2026-02-01'
GROUP BY category_id;
