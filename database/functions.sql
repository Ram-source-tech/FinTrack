USE fintrack;
DROP FUNCTION IF EXISTS fn_goal_completion_pct;
DELIMITER $$
CREATE FUNCTION fn_goal_completion_pct(p_saved DECIMAL(12,2), p_target DECIMAL(12,2))
RETURNS DECIMAL(6,2)
DETERMINISTIC
NO SQL
BEGIN
    IF p_target IS NULL OR p_target <= 0 THEN RETURN 0.00; END IF;
    RETURN LEAST(100.00, ROUND((GREATEST(p_saved,0) / p_target) * 100, 2));
END$$
DELIMITER ;
