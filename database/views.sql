USE fintrack;
DROP VIEW IF EXISTS v_monthly_user_summary;
CREATE VIEW v_monthly_user_summary AS
SELECT
    user_id,
    MIN(DATE_FORMAT(transaction_date, '%Y-%m-01')) AS month_start,
    SUM(CASE WHEN transaction_type = 'income' THEN amount ELSE 0 END) AS total_income,
    SUM(CASE WHEN transaction_type = 'expense' THEN amount ELSE 0 END) AS total_expenses,
    SUM(CASE WHEN transaction_type = 'income' THEN amount ELSE -amount END) AS net_savings,
    COUNT(*) AS transaction_count
FROM transactions
GROUP BY user_id, YEAR(transaction_date), MONTH(transaction_date);

DROP VIEW IF EXISTS v_budget_utilization;
CREATE VIEW v_budget_utilization AS
SELECT b.id AS budget_id, b.user_id, b.category_id, b.period_start, b.period_end,
       b.amount AS budget_amount, COALESCE(SUM(t.amount),0) AS spent_amount,
       ROUND(COALESCE(SUM(t.amount),0) / b.amount * 100, 2) AS utilization_pct,
       CASE WHEN COALESCE(SUM(t.amount),0) > b.amount THEN 'EXCEEDED'
            WHEN COALESCE(SUM(t.amount),0) >= b.amount * b.alert_threshold / 100 THEN 'WARNING'
            ELSE 'ON_TRACK' END AS budget_status
FROM budgets b
LEFT JOIN transactions t
  ON t.user_id = b.user_id AND t.transaction_type = 'expense'
 AND t.transaction_date BETWEEN b.period_start AND b.period_end
 AND (b.category_id IS NULL OR t.category_id = b.category_id)
GROUP BY b.id, b.user_id, b.category_id, b.period_start, b.period_end, b.amount, b.alert_threshold;
