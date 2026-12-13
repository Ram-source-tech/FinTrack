USE fintrack;
DROP PROCEDURE IF EXISTS sp_monthly_financial_report;
DELIMITER $$
CREATE PROCEDURE sp_monthly_financial_report(
    IN p_user_id BIGINT UNSIGNED,
    IN p_year INT,
    IN p_month INT
)
READS SQL DATA
BEGIN
    IF p_month < 1 OR p_month > 12 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Month must be between 1 and 12';
    END IF;
    SELECT
        COALESCE(SUM(CASE WHEN transaction_type='income' THEN amount ELSE 0 END),0) AS income,
        COALESCE(SUM(CASE WHEN transaction_type='expense' THEN amount ELSE 0 END),0) AS expenses,
        COALESCE(SUM(CASE WHEN transaction_type='income' THEN amount ELSE -amount END),0) AS net_savings,
        COUNT(*) AS transaction_count
    FROM transactions
    WHERE user_id = p_user_id
      AND transaction_date >= STR_TO_DATE(CONCAT(p_year,'-',LPAD(p_month,2,'0'),'-01'),'%Y-%m-%d')
      AND transaction_date < DATE_ADD(STR_TO_DATE(CONCAT(p_year,'-',LPAD(p_month,2,'0'),'-01'),'%Y-%m-%d'), INTERVAL 1 MONTH);

    SELECT c.name AS category, SUM(t.amount) AS expense_total,
           RANK() OVER (ORDER BY SUM(t.amount) DESC) AS spend_rank
    FROM transactions t
    INNER JOIN categories c ON c.id=t.category_id
    WHERE t.user_id=p_user_id AND t.transaction_type='expense'
      AND YEAR(t.transaction_date)=p_year AND MONTH(t.transaction_date)=p_month
    GROUP BY c.id,c.name
    ORDER BY expense_total DESC;
END$$
DELIMITER ;
