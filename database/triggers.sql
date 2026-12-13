USE fintrack;
DROP TRIGGER IF EXISTS trg_transactions_after_insert;
DROP TRIGGER IF EXISTS trg_transactions_after_update;
DROP TRIGGER IF EXISTS trg_transactions_after_delete;
DELIMITER $$
CREATE TRIGGER trg_transactions_after_insert AFTER INSERT ON transactions
FOR EACH ROW
BEGIN
    INSERT INTO transaction_audit_logs(transaction_id,user_id,action,old_values,new_values)
    VALUES(NEW.id,NEW.user_id,'INSERT',NULL,
      JSON_OBJECT('account_id',NEW.account_id,'category_id',NEW.category_id,
                  'transaction_type',NEW.transaction_type,'amount',NEW.amount,
                  'transaction_date',NEW.transaction_date,'description',NEW.description));
END$$
CREATE TRIGGER trg_transactions_after_update AFTER UPDATE ON transactions
FOR EACH ROW
BEGIN
    INSERT INTO transaction_audit_logs(transaction_id,user_id,action,old_values,new_values)
    VALUES(NEW.id,NEW.user_id,'UPDATE',
      JSON_OBJECT('account_id',OLD.account_id,'category_id',OLD.category_id,
                  'transaction_type',OLD.transaction_type,'amount',OLD.amount,
                  'transaction_date',OLD.transaction_date,'description',OLD.description),
      JSON_OBJECT('account_id',NEW.account_id,'category_id',NEW.category_id,
                  'transaction_type',NEW.transaction_type,'amount',NEW.amount,
                  'transaction_date',NEW.transaction_date,'description',NEW.description));
END$$
CREATE TRIGGER trg_transactions_after_delete AFTER DELETE ON transactions
FOR EACH ROW
BEGIN
    INSERT INTO transaction_audit_logs(transaction_id,user_id,action,old_values,new_values)
    VALUES(NULL,OLD.user_id,'DELETE',
      JSON_OBJECT('id',OLD.id,'account_id',OLD.account_id,'category_id',OLD.category_id,
                  'transaction_type',OLD.transaction_type,'amount',OLD.amount,
                  'transaction_date',OLD.transaction_date,'description',OLD.description),NULL);
END$$
DELIMITER ;
