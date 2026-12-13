# FinTrack ER Diagram

```mermaid
erDiagram
    USERS ||--o{ ACCOUNTS : owns
    USERS ||--o{ TRANSACTIONS : records
    USERS ||--o{ BUDGETS : plans
    USERS ||--o{ RECURRING_TRANSACTIONS : schedules
    USERS ||--o{ FINANCIAL_GOALS : tracks
    USERS ||--o{ CATEGORIES : creates
    USERS ||--o{ PAYMENT_METHODS : creates
    USERS ||--o{ TRANSACTION_AUDIT_LOGS : generates
    ACCOUNTS ||--o{ TRANSACTIONS : contains
    ACCOUNTS ||--o{ RECURRING_TRANSACTIONS : uses
    CATEGORIES ||--o{ TRANSACTIONS : classifies
    CATEGORIES ||--o{ BUDGETS : scopes
    CATEGORIES ||--o{ RECURRING_TRANSACTIONS : classifies
    PAYMENT_METHODS ||--o{ TRANSACTIONS : paid_by
    PAYMENT_METHODS ||--o{ RECURRING_TRANSACTIONS : uses
    TRANSACTIONS ||--o{ TRANSACTION_AUDIT_LOGS : audited_by

    USERS {
      BIGINT id PK
      VARCHAR full_name
      VARCHAR email UK
      VARCHAR password_hash
      CHAR currency
    }
    ACCOUNTS {
      BIGINT id PK
      BIGINT user_id FK
      VARCHAR name
      ENUM account_type
      DECIMAL opening_balance
    }
    CATEGORIES {
      BIGINT id PK
      BIGINT user_id FK "nullable for system"
      VARCHAR name
      ENUM category_type
    }
    PAYMENT_METHODS {
      BIGINT id PK
      BIGINT user_id FK "nullable for system"
      VARCHAR name
      ENUM method_type
    }
    TRANSACTIONS {
      BIGINT id PK
      BIGINT user_id FK
      BIGINT account_id FK
      BIGINT category_id FK
      BIGINT payment_method_id FK
      ENUM transaction_type
      DECIMAL amount
      DATE transaction_date
    }
    BUDGETS {
      BIGINT id PK
      BIGINT user_id FK
      BIGINT category_id FK "nullable overall budget"
      DATE period_start
      DATE period_end
      DECIMAL amount
    }
    RECURRING_TRANSACTIONS {
      BIGINT id PK
      BIGINT user_id FK
      BIGINT account_id FK
      BIGINT category_id FK
      ENUM frequency
      DATE next_due_date
    }
    FINANCIAL_GOALS {
      BIGINT id PK
      BIGINT user_id FK
      VARCHAR name
      DECIMAL target_amount
      DECIMAL saved_amount
    }
    TRANSACTION_AUDIT_LOGS {
      BIGINT id PK
      BIGINT transaction_id FK
      BIGINT user_id FK
      ENUM action
      JSON old_values
      JSON new_values
    }
```

A `NULL user_id` on a category/payment method means it is a built-in row shared across users. The `transactions.user_id` column remains the security boundary and all API queries are scoped by it.
