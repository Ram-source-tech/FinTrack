-- DEMO ONLY. Run schema.sql first. All sample data is synthetic.
USE fintrack;
INSERT INTO users (id,full_name,email,password_hash,currency,timezone) VALUES
(1,'Aarav Demo','aarav@fintrack.demo','scrypt$16384$8$1$CGbDBhfUNjIe55vdUkMQ8A==$_Ra9mDSWdBXgKN4rMjsxy5gXemL81koDXknpvbnFa-Z_eCMdIQBm50fN7s1Xlkr29yqq5Y9_oIUdAlmQoC_XUQ==','INR','Asia/Kolkata'),
(2,'Mira Demo','mira@fintrack.demo','scrypt$16384$8$1$b1Q1rn8Ca_DiHtlbFOn1pg==$jIxtVqhzAFjfFaSsl4jT8DHDcaBJF1bHONNAHLEIP2KUMzyxKwCoNEgss1B4lu87Lm37S2ABS3WpoDf2NDCRTQ==','INR','Asia/Kolkata'),
(3,'Dev Demo','dev@fintrack.demo','scrypt$16384$8$1$J72xYJC8U4381YXzCEM5mw==$x77XLUe65PMRn7FVAIW_aYvl8Vtq6WdT13EgrOfqjFHxuCwJotfCIEaohbQ50aAXOnozBnaXMX5yMq0Bs4rNXQ==','INR','Asia/Kolkata'),
(4,'Isha Demo','isha@fintrack.demo','scrypt$16384$8$1$Zaex-Hd4GjOjdXAmzeaDEg==$iHrxj-oTuqPyM61MLdiUqUUWdZ_ztbEhTLLZ6tLtp3uAgWRntx9C0LeEg-GCUFRXkKmAq0eYJLtMlbZFIyqSsw==','INR','Asia/Kolkata'),
(5,'Kabir Demo','kabir@fintrack.demo','scrypt$16384$8$1$szyJFi_u7--UHSePSAx4fA==$J069zrlueeOmx585XAmrUXibofedUraNCbZlSAXRjDNeJMr5QB5fvpz8_m28d4Xk8pPfv_0Ge3Szluhem-d14Q==','INR','Asia/Kolkata');

INSERT INTO accounts (id,user_id,name,account_type,opening_balance,currency) VALUES
(1,1,'Primary Bank','bank',12500.00,'INR'),(2,2,'Everyday Account','bank',8200.00,'INR'),
(3,3,'Salary Account','bank',18000.00,'INR'),(4,4,'Main Account','bank',9500.00,'INR'),
(5,5,'Personal Savings','savings',22000.00,'INR');

-- 12 months x 5 users x 4 transaction types/rows = 240 synthetic transaction rows.
INSERT INTO transactions
(user_id,account_id,category_id,payment_method_id,transaction_type,amount,transaction_date,description,reference_code)
WITH RECURSIVE months(n) AS (
    SELECT 0 UNION ALL SELECT n+1 FROM months WHERE n < 11
), demo_users(user_id,account_id,income_base,spend_base) AS (
    SELECT 1,1,52000,18000 UNION ALL SELECT 2,2,61000,22000 UNION ALL
    SELECT 3,3,48000,16000 UNION ALL SELECT 4,4,57000,21000 UNION ALL SELECT 5,5,72000,26000
)
SELECT u.user_id,u.account_id,10,3,'income',u.income_base + (m.n * 375) + (u.user_id * 125),
       DATE_ADD(DATE_FORMAT(DATE_SUB(CURDATE(),INTERVAL 11 MONTH),'%Y-%m-01'),INTERVAL m.n MONTH),
       'Monthly salary credit',CONCAT('DEMO-SAL-',u.user_id,'-',m.n)
FROM demo_users u CROSS JOIN months m
UNION ALL
SELECT u.user_id,u.account_id,1,2,'expense',ROUND(u.spend_base * 0.34 + (m.n * 41),2),
       DATE_ADD(DATE_FORMAT(DATE_SUB(CURDATE(),INTERVAL 11 MONTH),'%Y-%m-01'),INTERVAL m.n MONTH) + INTERVAL 2 DAY,
       'Groceries and dining',CONCAT('DEMO-FOOD-',u.user_id,'-',m.n)
FROM demo_users u CROSS JOIN months m
UNION ALL
SELECT u.user_id,u.account_id,7,1,'expense',ROUND(u.spend_base * 0.48,2),
       DATE_ADD(DATE_FORMAT(DATE_SUB(CURDATE(),INTERVAL 11 MONTH),'%Y-%m-01'),INTERVAL m.n MONTH) + INTERVAL 4 DAY,
       'Monthly house rent',CONCAT('DEMO-RENT-',u.user_id,'-',m.n)
FROM demo_users u CROSS JOIN months m
UNION ALL
SELECT u.user_id,u.account_id,2,2,'expense',ROUND(u.spend_base * 0.18 + (m.n * 17),2),
       DATE_ADD(DATE_FORMAT(DATE_SUB(CURDATE(),INTERVAL 11 MONTH),'%Y-%m-01'),INTERVAL m.n MONTH) + INTERVAL 8 DAY,
       'Local commute and fuel',CONCAT('DEMO-TRNS-',u.user_id,'-',m.n)
FROM demo_users u CROSS JOIN months m;

INSERT INTO budgets (user_id,category_id,period_start,period_end,amount,alert_threshold,notes) VALUES
(1,NULL,DATE_FORMAT(CURDATE(),'%Y-%m-01'),LAST_DAY(CURDATE()),35000,80,'Overall monthly spending limit'),
(1,1,DATE_FORMAT(CURDATE(),'%Y-%m-01'),LAST_DAY(CURDATE()),8500,80,'Food budget'),
(1,2,DATE_FORMAT(CURDATE(),'%Y-%m-01'),LAST_DAY(CURDATE()),5000,75,'Travel budget'),
(2,NULL,DATE_FORMAT(CURDATE(),'%Y-%m-01'),LAST_DAY(CURDATE()),42000,80,'Overall monthly spending limit'),
(2,1,DATE_FORMAT(CURDATE(),'%Y-%m-01'),LAST_DAY(CURDATE()),9000,80,'Food budget'),
(3,NULL,DATE_FORMAT(CURDATE(),'%Y-%m-01'),LAST_DAY(CURDATE()),30000,80,'Overall monthly spending limit'),
(4,NULL,DATE_FORMAT(CURDATE(),'%Y-%m-01'),LAST_DAY(CURDATE()),39000,80,'Overall monthly spending limit'),
(5,NULL,DATE_FORMAT(CURDATE(),'%Y-%m-01'),LAST_DAY(CURDATE()),50000,85,'Overall monthly spending limit');

INSERT INTO recurring_transactions
(user_id,account_id,category_id,payment_method_id,transaction_type,amount,description,frequency,start_date,next_due_date)
VALUES
(1,1,7,1,'expense',15000,'House rent','monthly',DATE_SUB(CURDATE(),INTERVAL 5 MONTH),DATE_ADD(DATE_FORMAT(CURDATE(),'%Y-%m-01'),INTERVAL 1 MONTH)),
(1,1,8,2,'expense',1800,'Internet and utilities','monthly',DATE_SUB(CURDATE(),INTERVAL 3 MONTH),DATE_ADD(CURDATE(),INTERVAL 10 DAY)),
(2,2,10,3,'income',61000,'Monthly salary','monthly',DATE_SUB(CURDATE(),INTERVAL 8 MONTH),DATE_ADD(DATE_FORMAT(CURDATE(),'%Y-%m-01'),INTERVAL 1 MONTH)),
(3,3,4,2,'expense',2500,'Online course subscription','monthly',CURDATE(),DATE_ADD(CURDATE(),INTERVAL 1 MONTH)),
(4,4,2,1,'expense',900,'Weekly commute pass','weekly',CURDATE(),DATE_ADD(CURDATE(),INTERVAL 7 DAY)),
(5,5,11,6,'income',5000,'Monthly freelance retainer','monthly',CURDATE(),DATE_ADD(CURDATE(),INTERVAL 1 MONTH));

INSERT INTO financial_goals (user_id,name,target_amount,saved_amount,target_date,status,notes) VALUES
(1,'Emergency Fund',150000,62000,DATE_ADD(CURDATE(),INTERVAL 12 MONTH),'active','Build a six-month safety buffer'),
(1,'New Laptop',90000,42000,DATE_ADD(CURDATE(),INTERVAL 8 MONTH),'active','Savings for a work laptop'),
(2,'Travel Fund',80000,27500,DATE_ADD(CURDATE(),INTERVAL 10 MONTH),'active','Annual travel savings'),
(3,'Certification Budget',25000,25000,CURDATE(),'completed','Professional upskilling'),
(4,'Home Deposit',300000,75500,DATE_ADD(CURDATE(),INTERVAL 24 MONTH),'active','Long-term savings'),
(5,'Investment Starter',100000,38000,DATE_ADD(CURDATE(),INTERVAL 15 MONTH),'active','Initial investment corpus');
