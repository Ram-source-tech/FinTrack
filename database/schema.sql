-- FinTrack | MySQL 8.0+ relational schema
-- WARNING: this setup script DROPS and recreates the FinTrack tables; all existing
-- FinTrack data is permanently removed. Run only on a fresh/disposable database.
-- Run as a MySQL user with CREATE DATABASE privileges.
CREATE DATABASE IF NOT EXISTS fintrack CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
USE fintrack;

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;
DROP TABLE IF EXISTS transaction_audit_logs;
DROP TABLE IF EXISTS transactions;
DROP TABLE IF EXISTS recurring_transactions;
DROP TABLE IF EXISTS budgets;
DROP TABLE IF EXISTS financial_goals;
DROP TABLE IF EXISTS payment_methods;
DROP TABLE IF EXISTS categories;
DROP TABLE IF EXISTS accounts;
DROP TABLE IF EXISTS users;
SET FOREIGN_KEY_CHECKS = 1;

CREATE TABLE users (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    full_name VARCHAR(120) NOT NULL,
    email VARCHAR(255) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    currency CHAR(3) NOT NULL DEFAULT 'INR',
    timezone VARCHAR(64) NOT NULL DEFAULT 'Asia/Kolkata',
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    CONSTRAINT uq_users_email UNIQUE (email),
    CONSTRAINT chk_users_currency CHECK (currency REGEXP '^[A-Z]{3}$')
) ENGINE=InnoDB;

CREATE TABLE accounts (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    user_id BIGINT UNSIGNED NOT NULL,
    name VARCHAR(100) NOT NULL,
    account_type ENUM('cash','bank','savings','credit_card','investment','other') NOT NULL DEFAULT 'bank',
    opening_balance DECIMAL(12,2) NOT NULL DEFAULT 0.00,
    currency CHAR(3) NOT NULL DEFAULT 'INR',
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    CONSTRAINT uq_accounts_user_name UNIQUE (user_id, name),
    CONSTRAINT chk_accounts_opening_balance CHECK (opening_balance >= 0),
    CONSTRAINT fk_accounts_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE categories (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    user_id BIGINT UNSIGNED NULL COMMENT 'NULL means a built-in category shared by all users',
    name VARCHAR(80) NOT NULL,
    category_type ENUM('income','expense') NOT NULL,
    icon VARCHAR(50) NOT NULL DEFAULT 'circle-dollar-sign',
    color CHAR(7) NOT NULL DEFAULT '#64748b',
    is_system BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    CONSTRAINT uq_categories_user_name_type UNIQUE (user_id, name, category_type),
    CONSTRAINT chk_categories_color CHECK (color REGEXP '^#[0-9A-Fa-f]{6}$'),
    CONSTRAINT fk_categories_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_categories_type (category_type),
    INDEX idx_categories_user_type (user_id, category_type)
) ENGINE=InnoDB;

CREATE TABLE payment_methods (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    user_id BIGINT UNSIGNED NULL COMMENT 'NULL means a built-in payment method',
    name VARCHAR(60) NOT NULL,
    method_type ENUM('cash','debit_card','credit_card','upi','net_banking','wallet','other') NOT NULL,
    is_system BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    CONSTRAINT uq_payment_methods_user_name UNIQUE (user_id, name),
    CONSTRAINT fk_payment_methods_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_payment_methods_user (user_id)
) ENGINE=InnoDB;

CREATE TABLE transactions (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    user_id BIGINT UNSIGNED NOT NULL,
    account_id BIGINT UNSIGNED NOT NULL,
    category_id BIGINT UNSIGNED NOT NULL,
    payment_method_id BIGINT UNSIGNED NULL,
    transaction_type ENUM('income','expense') NOT NULL,
    amount DECIMAL(12,2) NOT NULL,
    transaction_date DATE NOT NULL,
    description VARCHAR(500) NOT NULL,
    reference_code VARCHAR(80) NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    CONSTRAINT chk_transactions_amount CHECK (amount > 0),
    CONSTRAINT uq_transactions_reference UNIQUE (user_id, reference_code),
    CONSTRAINT fk_transactions_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT fk_transactions_account FOREIGN KEY (account_id) REFERENCES accounts(id) ON DELETE RESTRICT,
    CONSTRAINT fk_transactions_category FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE RESTRICT,
    CONSTRAINT fk_transactions_payment_method FOREIGN KEY (payment_method_id) REFERENCES payment_methods(id) ON DELETE SET NULL,
    INDEX idx_transactions_user_date (user_id, transaction_date DESC),
    INDEX idx_transactions_user_type_date (user_id, transaction_type, transaction_date),
    INDEX idx_transactions_user_category_date (user_id, category_id, transaction_date),
    INDEX idx_transactions_account_date (account_id, transaction_date),
    FULLTEXT INDEX ft_transactions_description (description)
) ENGINE=InnoDB;

CREATE TABLE budgets (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    user_id BIGINT UNSIGNED NOT NULL,
    category_id BIGINT UNSIGNED NULL COMMENT 'NULL represents an overall monthly budget',
    period_start DATE NOT NULL,
    period_end DATE NOT NULL,
    amount DECIMAL(12,2) NOT NULL,
    alert_threshold DECIMAL(5,2) NOT NULL DEFAULT 80.00,
    notes VARCHAR(255) NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    CONSTRAINT chk_budgets_amount CHECK (amount > 0),
    CONSTRAINT chk_budgets_period CHECK (period_end >= period_start),
    CONSTRAINT chk_budgets_threshold CHECK (alert_threshold BETWEEN 1 AND 100),
    CONSTRAINT fk_budgets_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT fk_budgets_category FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE RESTRICT,
    INDEX idx_budgets_user_period (user_id, period_start, period_end),
    INDEX idx_budgets_user_category_period (user_id, category_id, period_start)
) ENGINE=InnoDB;

CREATE TABLE recurring_transactions (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    user_id BIGINT UNSIGNED NOT NULL,
    account_id BIGINT UNSIGNED NOT NULL,
    category_id BIGINT UNSIGNED NOT NULL,
    payment_method_id BIGINT UNSIGNED NULL,
    transaction_type ENUM('income','expense') NOT NULL,
    amount DECIMAL(12,2) NOT NULL,
    description VARCHAR(500) NOT NULL,
    frequency ENUM('weekly','monthly','yearly') NOT NULL,
    start_date DATE NOT NULL,
    next_due_date DATE NOT NULL,
    end_date DATE NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    last_generated_at DATETIME NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    CONSTRAINT chk_recurring_amount CHECK (amount > 0),
    CONSTRAINT chk_recurring_dates CHECK (end_date IS NULL OR end_date >= start_date),
    CONSTRAINT fk_recurring_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT fk_recurring_account FOREIGN KEY (account_id) REFERENCES accounts(id) ON DELETE RESTRICT,
    CONSTRAINT fk_recurring_category FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE RESTRICT,
    CONSTRAINT fk_recurring_payment_method FOREIGN KEY (payment_method_id) REFERENCES payment_methods(id) ON DELETE SET NULL,
    INDEX idx_recurring_user_due (user_id, is_active, next_due_date)
) ENGINE=InnoDB;

CREATE TABLE financial_goals (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    user_id BIGINT UNSIGNED NOT NULL,
    name VARCHAR(120) NOT NULL,
    target_amount DECIMAL(12,2) NOT NULL,
    saved_amount DECIMAL(12,2) NOT NULL DEFAULT 0.00,
    target_date DATE NULL,
    status ENUM('active','completed','paused','cancelled') NOT NULL DEFAULT 'active',
    notes VARCHAR(500) NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    CONSTRAINT chk_goals_target CHECK (target_amount > 0),
    CONSTRAINT chk_goals_saved CHECK (saved_amount >= 0),
    CONSTRAINT fk_goals_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_goals_user_status (user_id, status)
) ENGINE=InnoDB;

CREATE TABLE transaction_audit_logs (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    transaction_id BIGINT UNSIGNED NULL,
    user_id BIGINT UNSIGNED NULL,
    action ENUM('INSERT','UPDATE','DELETE') NOT NULL,
    old_values JSON NULL,
    new_values JSON NULL,
    changed_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    CONSTRAINT fk_audit_transaction FOREIGN KEY (transaction_id) REFERENCES transactions(id) ON DELETE SET NULL,
    CONSTRAINT fk_audit_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL,
    INDEX idx_audit_user_changed (user_id, changed_at DESC),
    INDEX idx_audit_transaction (transaction_id)
) ENGINE=InnoDB;

-- Built-in categories. NULL user_id makes these available to every account.
INSERT INTO categories (user_id,name,category_type,icon,color,is_system) VALUES
(NULL,'Food','expense','utensils','#F59E0B',TRUE),
(NULL,'Transport','expense','car-front','#3B82F6',TRUE),
(NULL,'Shopping','expense','shopping-bag','#A855F7',TRUE),
(NULL,'Education','expense','graduation-cap','#14B8A6',TRUE),
(NULL,'Healthcare','expense','heart-pulse','#EF4444',TRUE),
(NULL,'Entertainment','expense','clapperboard','#EC4899',TRUE),
(NULL,'Rent','expense','house','#64748B',TRUE),
(NULL,'Bills','expense','receipt-text','#F97316',TRUE),
(NULL,'Other Expense','expense','circle-ellipsis','#94A3B8',TRUE),
(NULL,'Salary','income','briefcase-business','#10B981',TRUE),
(NULL,'Freelance','income','laptop','#06B6D4',TRUE),
(NULL,'Other Income','income','wallet','#84CC16',TRUE);

INSERT INTO payment_methods (user_id,name,method_type,is_system) VALUES
(NULL,'Cash','cash',TRUE),(NULL,'UPI','upi',TRUE),(NULL,'Debit Card','debit_card',TRUE),
(NULL,'Credit Card','credit_card',TRUE),(NULL,'Net Banking','net_banking',TRUE),(NULL,'Wallet','wallet',TRUE);
