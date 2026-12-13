-- FinTrack Advanced SQL Workbook | MySQL 8.0+
-- Execute schema.sql, sample_data.sql, views.sql, procedures.sql, functions.sql, triggers.sql first.
USE fintrack;

-- 01. INNER JOIN: transactions enriched with category names.
SELECT t.id,t.transaction_date,t.description,t.amount,c.name AS category
FROM transactions t INNER JOIN categories c ON c.id=t.category_id
WHERE t.user_id=1 ORDER BY t.transaction_date DESC LIMIT 5;
-- Sample shape: id | date | description | amount | category

-- 02. LEFT JOIN: show every category, including categories with zero spend.
SELECT c.name,COALESCE(SUM(t.amount),0) AS spend
FROM categories c LEFT JOIN transactions t
  ON t.category_id=c.id AND t.user_id=1 AND t.transaction_type='expense'
GROUP BY c.id,c.name ORDER BY spend DESC;

-- 03. RIGHT JOIN: retain all categories even when there are no matching transactions.
SELECT c.name,COUNT(t.id) AS transaction_count
FROM transactions t RIGHT JOIN categories c ON c.id=t.category_id AND t.user_id=1
GROUP BY c.id,c.name ORDER BY c.name;

-- 04. Multi-table JOIN: payment method, account, category and transaction details.
SELECT t.id,t.amount,t.transaction_type,a.name AS account,c.name AS category,pm.name AS payment_method
FROM transactions t JOIN accounts a ON a.id=t.account_id
JOIN categories c ON c.id=t.category_id
LEFT JOIN payment_methods pm ON pm.id=t.payment_method_id
WHERE t.user_id=1 ORDER BY t.transaction_date DESC LIMIT 20;

-- 05. Nested subquery: categories whose expense is above the user's average category spend.
SELECT c.name,SUM(t.amount) AS category_spend
FROM transactions t JOIN categories c ON c.id=t.category_id
WHERE t.user_id=1 AND t.transaction_type='expense'
GROUP BY c.id,c.name
HAVING SUM(t.amount) > (
  SELECT AVG(category_total) FROM (
    SELECT SUM(amount) AS category_total FROM transactions
    WHERE user_id=1 AND transaction_type='expense' GROUP BY category_id
  ) AS category_totals
);

-- 06. Correlated subquery: latest transaction for each account.
SELECT a.id,a.name,
 (SELECT MAX(t.transaction_date) FROM transactions t WHERE t.account_id=a.id) AS last_transaction_date
FROM accounts a WHERE a.user_id=1;

-- 07. GROUP BY + HAVING: months with expenses above ₹10,000.
SELECT MIN(DATE_FORMAT(transaction_date,'%Y-%m')) AS month,SUM(amount) AS expense_total
FROM transactions WHERE user_id=1 AND transaction_type='expense'
GROUP BY YEAR(transaction_date),MONTH(transaction_date)
HAVING SUM(amount)>10000 ORDER BY month;

-- 08. CTE: aggregate monthly income and expenses before calculating net savings.
WITH monthly AS (
 SELECT MIN(DATE_FORMAT(transaction_date,'%Y-%m-01')) AS month_start,
 SUM(CASE WHEN transaction_type='income' THEN amount ELSE 0 END) AS income,
 SUM(CASE WHEN transaction_type='expense' THEN amount ELSE 0 END) AS expenses
 FROM transactions WHERE user_id=1 GROUP BY YEAR(transaction_date),MONTH(transaction_date)
)
SELECT month_start,income,expenses,income-expenses AS net_savings
FROM monthly ORDER BY month_start;

-- 09. Window RANK(): rank categories by monthly expense.
SELECT category,expense_total,RANK() OVER (ORDER BY expense_total DESC) AS spend_rank
FROM (
 SELECT c.name AS category,SUM(t.amount) AS expense_total
 FROM transactions t JOIN categories c ON c.id=t.category_id
 WHERE t.user_id=1 AND t.transaction_type='expense'
   AND YEAR(t.transaction_date)=YEAR(CURDATE()) AND MONTH(t.transaction_date)=MONTH(CURDATE())
 GROUP BY c.id,c.name
) ranked;

-- 10. DENSE_RANK(): category ranks without gaps for ties.
SELECT category,expense_total,DENSE_RANK() OVER (ORDER BY expense_total DESC) AS dense_rank
FROM (
 SELECT c.name AS category,SUM(t.amount) AS expense_total
 FROM transactions t JOIN categories c ON c.id=t.category_id
 WHERE t.user_id=1 AND t.transaction_type='expense' GROUP BY c.id,c.name
) x;

-- 11. SUM() OVER(): running monthly expense total.
WITH monthly AS (
 SELECT MIN(DATE_FORMAT(transaction_date,'%Y-%m-01')) AS month_start,SUM(amount) AS monthly_expense
 FROM transactions WHERE user_id=1 AND transaction_type='expense'
 GROUP BY YEAR(transaction_date),MONTH(transaction_date)
)
SELECT month_start,monthly_expense,
 SUM(monthly_expense) OVER (ORDER BY month_start ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS running_expense
FROM monthly ORDER BY month_start;

-- 12. CASE: classify budget utilization into health statuses.
SELECT budget_id,budget_amount,spent_amount,utilization_pct,
 CASE WHEN utilization_pct>100 THEN 'Over budget'
      WHEN utilization_pct>=80 THEN 'Near limit' ELSE 'Healthy' END AS status_label
FROM v_budget_utilization WHERE user_id=1;

-- 13. View: monthly financial summary for a user.
SELECT * FROM v_monthly_user_summary WHERE user_id=1 ORDER BY month_start DESC;

-- 14. Stored procedure: returns monthly totals and ranked category spend as two result sets.
CALL sp_monthly_financial_report(1,YEAR(CURDATE()),MONTH(CURDATE()));

-- 15. Stored function: savings goal completion percentage.
SELECT name,saved_amount,target_amount,
 fn_goal_completion_pct(saved_amount,target_amount) AS completion_pct
FROM financial_goals WHERE user_id=1;

-- 16. Highest spending category for a user across all available history.
SELECT c.name,SUM(t.amount) AS total_spend
FROM transactions t JOIN categories c ON c.id=t.category_id
WHERE t.user_id=1 AND t.transaction_type='expense'
GROUP BY c.id,c.name ORDER BY total_spend DESC LIMIT 1;

-- 17. Top five expense categories.
SELECT c.name,SUM(t.amount) AS total_spend
FROM transactions t JOIN categories c ON c.id=t.category_id
WHERE t.user_id=1 AND t.transaction_type='expense'
GROUP BY c.id,c.name ORDER BY total_spend DESC LIMIT 5;

-- 18. Monthly savings calculation.
SELECT YEAR(transaction_date) AS year_no,MONTH(transaction_date) AS month_no,
 SUM(CASE WHEN transaction_type='income' THEN amount ELSE 0 END) AS income,
 SUM(CASE WHEN transaction_type='expense' THEN amount ELSE 0 END) AS expenses,
 SUM(CASE WHEN transaction_type='income' THEN amount ELSE -amount END) AS savings
FROM transactions WHERE user_id=1 GROUP BY YEAR(transaction_date),MONTH(transaction_date)
ORDER BY year_no,month_no;

-- 19. Income versus expenses by month.
SELECT MIN(DATE_FORMAT(transaction_date,'%Y-%m')) AS month,
 SUM(IF(transaction_type='income',amount,0)) AS income,
 SUM(IF(transaction_type='expense',amount,0)) AS expenses
FROM transactions WHERE user_id=1 GROUP BY YEAR(transaction_date),MONTH(transaction_date) ORDER BY month;

-- 20. Users with the highest net savings (cross-user admin/portfolio analytics).
SELECT u.full_name,
 SUM(CASE WHEN t.transaction_type='income' THEN t.amount ELSE -t.amount END) AS net_savings
FROM users u JOIN transactions t ON t.user_id=u.id
GROUP BY u.id,u.full_name ORDER BY net_savings DESC;

-- 21. Budget exceeded analysis using budget view.
SELECT budget_id,category_id,budget_amount,spent_amount,utilization_pct
FROM v_budget_utilization WHERE user_id=1 AND budget_status='EXCEEDED';

-- 22. Monthly expense ranking using DENSE_RANK across categories for a chosen year.
WITH category_month AS (
 SELECT MONTH(t.transaction_date) AS month_no,c.name AS category,SUM(t.amount) AS spend
 FROM transactions t JOIN categories c ON c.id=t.category_id
 WHERE t.user_id=1 AND t.transaction_type='expense' AND YEAR(t.transaction_date)=YEAR(CURDATE())
 GROUP BY MONTH(t.transaction_date),c.id,c.name
)
SELECT month_no,category,spend,
 DENSE_RANK() OVER (PARTITION BY month_no ORDER BY spend DESC) AS month_rank
FROM category_month ORDER BY month_no,month_rank;

-- 23. Recurring expense summary by frequency.
SELECT frequency,COUNT(*) AS recurring_count,SUM(amount) AS scheduled_amount
FROM recurring_transactions WHERE user_id=1 AND is_active=TRUE AND transaction_type='expense'
GROUP BY frequency;

-- 24. Financial transaction audit history (trigger generated).
SELECT id,transaction_id,action,old_values,new_values,changed_at
FROM transaction_audit_logs WHERE user_id=1 ORDER BY changed_at DESC LIMIT 25;

-- 25. Search transactions by date range and a partial description.
SELECT id,transaction_date,description,amount FROM transactions
WHERE user_id=1 AND transaction_date BETWEEN DATE_SUB(CURDATE(),INTERVAL 90 DAY) AND CURDATE()
  AND description LIKE '%rent%' ORDER BY transaction_date DESC;

-- 26. Pagination: deterministic page 2 (20 rows per page).
SELECT id,transaction_date,description,transaction_type,amount
FROM transactions WHERE user_id=1
ORDER BY transaction_date DESC,id DESC LIMIT 20 OFFSET 20;

-- 27. Aggregate profile: totals, averages, maximum and count.
SELECT COUNT(*) AS transaction_count,SUM(amount) AS gross_flow,
 AVG(amount) AS average_transaction,MAX(amount) AS largest_transaction
FROM transactions WHERE user_id=1;

-- 28. Date functions: daily spend for the trailing 30 days.
SELECT DATE(transaction_date) AS spend_day,SUM(amount) AS daily_spend
FROM transactions WHERE user_id=1 AND transaction_type='expense'
  AND transaction_date>=DATE_SUB(CURDATE(),INTERVAL 30 DAY)
GROUP BY DATE(transaction_date) ORDER BY spend_day;

-- 29. Accounts with no transactions (LEFT JOIN + NULL filtering).
SELECT a.id,a.name FROM accounts a LEFT JOIN transactions t ON t.account_id=a.id
WHERE a.user_id=1 AND t.id IS NULL;

-- 30. Budget utilization by named category (overall budgets included as 'All categories').
SELECT COALESCE(c.name,'All categories') AS budget_scope,
       b.amount AS budget_amount,COALESCE(SUM(t.amount),0) AS actual_spend,
       ROUND(COALESCE(SUM(t.amount),0)/b.amount*100,2) AS used_pct
FROM budgets b LEFT JOIN categories c ON c.id=b.category_id
LEFT JOIN transactions t ON t.user_id=b.user_id AND t.transaction_type='expense'
 AND t.transaction_date BETWEEN b.period_start AND b.period_end
 AND (b.category_id IS NULL OR t.category_id=b.category_id)
WHERE b.user_id=1 GROUP BY b.id,c.name,b.amount;

-- 31. Compare a user's expense with their own historical category average (correlated subquery).
SELECT t.id,t.description,t.amount,c.name
FROM transactions t JOIN categories c ON c.id=t.category_id
WHERE t.user_id=1 AND t.transaction_type='expense'
  AND t.amount > (SELECT AVG(t2.amount) FROM transactions t2
                  WHERE t2.user_id=t.user_id AND t2.category_id=t.category_id
                    AND t2.transaction_type='expense')
ORDER BY t.amount DESC LIMIT 20;

-- 32. Conditional aggregation: transaction counts by type for each month.
SELECT MIN(DATE_FORMAT(transaction_date,'%Y-%m')) AS month,
 SUM(transaction_type='income') AS income_count,
 SUM(transaction_type='expense') AS expense_count
FROM transactions WHERE user_id=1 GROUP BY YEAR(transaction_date),MONTH(transaction_date) ORDER BY month;

-- 33. Savings goals ordered by remaining amount.
SELECT name,target_amount,saved_amount,target_amount-saved_amount AS remaining,
 fn_goal_completion_pct(saved_amount,target_amount) AS completion_pct
FROM financial_goals WHERE user_id=1 AND status='active' ORDER BY remaining;

-- 34. Transactions with user-defined or system categories and ownership visibility.
SELECT t.id,t.description,c.name,c.user_id AS category_owner
FROM transactions t JOIN categories c ON c.id=t.category_id
WHERE t.user_id=1 AND (c.user_id IS NULL OR c.user_id=t.user_id);

-- 35. EXPLAIN: inspect the access path for a scoped date-range query.
EXPLAIN SELECT id,transaction_date,amount FROM transactions
WHERE user_id=1 AND transaction_type='expense'
  AND transaction_date >= DATE_SUB(CURDATE(),INTERVAL 1 MONTH)
ORDER BY transaction_date DESC LIMIT 50;

-- 36. Atomic transaction / rollback demonstration (demo data required; use a disposable DB).
-- Audit-trigger inserts participate in this same transaction and are rolled back too.
-- START TRANSACTION;
-- INSERT INTO transactions(user_id,account_id,category_id,payment_method_id,transaction_type,amount,transaction_date,description,reference_code)
-- VALUES(1,1,1,2,'expense',1.00,CURDATE(),'Rollback demonstration row','SQL-ROLLBACK-EXAMPLE');
-- ROLLBACK; -- the transaction row and its trigger audit row are both removed.
-- For a committed test instead, replace ROLLBACK with COMMIT and use a unique reference_code.

/*
ILLUSTRATIVE SAMPLE OUTPUTS
---------------------------
The following are output examples (column names and representative formatting), not a claim that
these rows were produced by executing MySQL in the build environment. Actual amounts vary with
CURDATE() and the synthetic demo seed.

Query 01 (INNER JOIN):
+----+--------------+-----------------------+---------+----------+
| id | date         | description           | amount  | category |
+----+--------------+-----------------------+---------+----------+
| .. | YYYY-MM-DD   | Monthly salary credit | 52xxx.00| Salary   |
| .. | YYYY-MM-DD   | House rent            |  8640.00| Rent     |
+----+--------------+-----------------------+---------+----------+

Query 08 (CTE monthly summary):
+------------+----------+-----------+-------------+
| month_start| income   | expenses  | net_savings |
+------------+----------+-----------+-------------+
| YYYY-MM-01 | 52xxx.00 | 18xxx.00  | 33xxx.00    |
+------------+----------+-----------+-------------+

Query 16 (highest spending category):
+----------+-------------+
| name     | total_spend |
+----------+-------------+
| Rent     | 12 * 8640.00|
+----------+-------------+

Query 21 (budget exceeded analysis):
+-----------+--------------+-------------+----------------+
| budget_id | budget_amount| spent_amount| utilization_pct|
+-----------+--------------+-------------+----------------+
| ...       | ...          | ...         | ...            |
+-----------+--------------+-------------+----------------+

Query 24 (audit history):
+----+----------------+--------+------------+----------------+---------------------+
| id | transaction_id | action | old_values | new_values     | changed_at          |
+----+----------------+--------+------------+----------------+---------------------+
| .. | ..             | INSERT | NULL       | JSON document  | YYYY-MM-DD hh:mm:ss |
+----+----------------+--------+------------+----------------+---------------------+
*/

/* Additional representative sample outputs (illustrative values; all columns are query-derived)
Q02: name | spend                         -> Food | approx. 76,146.00
Q03: name | transaction_count             -> Healthcare | 0
Q04: id | amount | transaction_type | account | category | payment_method
     101 | 65250.00 | income | Primary Bank | Salary | Debit Card
Q05: name | category_spend                -> Rent | 103,680.00
Q06: id | name | last_transaction_date     -> 1 | Primary Bank | YYYY-MM-DD
Q07: month | expense_total                -> YYYY-MM | 18,xxx.00
Q09: category | expense_total | spend_rank -> Rent | 8,640.00 | 1
Q10: category | expense_total | dense_rank -> Rent | 103,680.00 | 1
Q11: month_start | monthly_expense | running_expense
     YYYY-MM-01 | 18,000.00 | 18,000.00
Q12: budget_id | budget_amount | spent_amount | utilization_pct | status_label
     1 | 35,000.00 | 18,xxx.00 | 52.xx | Healthy
Q13: user_id | month_start | total_income | total_expenses | net_savings | transaction_count
     1 | YYYY-MM-01 | 52,xxx.00 | 18,xxx.00 | 33,xxx.00 | 4
Q14: First result set: income | expenses | net_savings | transaction_count; second: category | expense_total | spend_rank
Q15: name | saved_amount | target_amount | completion_pct -> Emergency Fund | 62,000.00 | 150,000.00 | 41.33
Q17: name | total_spend             -> Rent | 103,680.00
Q18: year_no | month_no | income | expenses | savings -> 2026 | 12 | 56,250.00 | 18,xxx.00 | 37,xxx.00
Q19: month | income | expenses     -> YYYY-MM | 56,xxx.00 | 18,xxx.00
Q20: full_name | net_savings         -> Kabir Demo | 5xx,xxx.00
Q22: month_no | category | spend | month_rank -> 12 | Rent | 8,640.00 | 1
Q23: frequency | recurring_count | scheduled_amount -> monthly | 2 | 16,800.00
Q25: id | transaction_date | description | amount -> 15 | YYYY-MM-DD | Monthly house rent | 8,640.00
Q26: id | transaction_date | description | transaction_type | amount -> 21 | YYYY-MM-DD | Groceries and dining | expense | 6,120.00
Q27: transaction_count | gross_flow | average_transaction | largest_transaction -> 48 | 8xx,xxx.00 | 1x,xxx.00 | 56,xxx.00
Q28: spend_day | daily_spend -> YYYY-MM-DD | 6,120.00
Q29: id | name -> (no rows when every account has transactions)
Q30: budget_scope | budget_amount | actual_spend | used_pct -> Overall budget | 35,000.00 | 18,xxx.00 | 52.xx
Q31: id | description | amount | name -> 22 | Monthly house rent | 8,640.00 | Rent
Q32: month | income_count | expense_count -> YYYY-MM | 1 | 3
Q33: name | target_amount | saved_amount | remaining | completion_pct
     Emergency Fund | 150,000.00 | 62,000.00 | 88,000.00 | 41.33
Q34: id | description | name | category_owner -> 101 | Groceries and dining | Food | NULL
Q35: EXPLAIN output includes id, select_type, table, partitions, type, possible_keys, key, key_len, ref, rows, filtered, Extra.
Q36: after ROLLBACK -> zero rows remain for reference_code 'SQL-ROLLBACK-EXAMPLE' and no matching audit event is committed.
*/
