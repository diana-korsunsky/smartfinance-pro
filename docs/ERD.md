# Database ERD

The database uses PostgreSQL with SQLAlchemy ORM models and Alembic migrations.
All finance records are user-scoped.

```mermaid
erDiagram
    USERS ||--o{ ACCOUNTS : owns
    USERS ||--o{ CATEGORIES : owns
    USERS ||--o{ TRANSACTIONS : owns
    USERS ||--o{ BUDGETS : owns
    USERS ||--o{ FINANCIAL_GOALS : owns
    USERS ||--o{ CONVERSATION_HISTORY : owns

    CATEGORIES ||--o{ CATEGORIES : parent
    CATEGORIES ||--o{ TRANSACTIONS : classifies
    CATEGORIES ||--o{ BUDGETS : limits
    ACCOUNTS ||--o{ TRANSACTIONS : records

    USERS {
        uuid id PK
        string email UK
        string password_hash
        string first_name
        string last_name
        string role
        boolean is_active
        datetime created_at
        datetime updated_at
    }

    ACCOUNTS {
        uuid id PK
        uuid user_id FK
        string name
        string account_type
        string currency
        decimal initial_balance
        decimal current_balance
        boolean is_active
        datetime created_at
        datetime updated_at
    }

    CATEGORIES {
        uuid id PK
        uuid user_id FK
        uuid parent_id FK
        string name
        string category_type
        string color
        string icon
        boolean is_system
        boolean is_active
        datetime created_at
        datetime updated_at
    }

    TRANSACTIONS {
        uuid id PK
        uuid user_id FK
        uuid account_id FK
        uuid category_id FK
        string transaction_type
        decimal amount
        string currency
        datetime occurred_at
        string description
        string merchant
        text notes
        string external_id
        datetime created_at
        datetime updated_at
    }

    BUDGETS {
        uuid id PK
        uuid user_id FK
        uuid category_id FK
        string name
        decimal amount
        string currency
        string period
        date start_date
        date end_date
        boolean is_active
        datetime created_at
        datetime updated_at
    }

    FINANCIAL_GOALS {
        uuid id PK
        uuid user_id FK
        string name
        decimal target_amount
        decimal current_amount
        string currency
        date target_date
        string priority
        string status
        text description
        datetime created_at
        datetime updated_at
    }

    CONVERSATION_HISTORY {
        uuid id PK
        uuid user_id FK
        string session_id
        string message_role
        text content
        string tool_name
        json metadata_json
        datetime created_at
    }
```

## Relationship Summary

- A user owns accounts, categories, transactions, budgets, goals, and chat
  memory.
- A transaction belongs to one account and may belong to one category.
- A category can have a parent category for future nested reporting.
- A budget may target one category or all expenses when `category_id` is null.
- Conversation history stores user, assistant, and tool messages by session.

## Important Constraints

- User email is unique.
- Money values use fixed precision decimals.
- Transaction, budget, and goal status fields are validated at the API layer.
- Foreign keys protect user-owned relationships.
- Soft deactivation is used for categories and budgets.
