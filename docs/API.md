# API Documentation

Base URL:

```text
http://localhost:5000/api/v1
```

Most endpoints require an access token:

```http
Authorization: Bearer <access_token>
```

Error responses use a centralized JSON format:

```json
{
  "error": {
    "code": "validation_error",
    "message": "Request validation failed.",
    "path": "/api/v1/example"
  }
}
```

## Health

| Method | Endpoint | Auth | Description |
| --- | --- | --- | --- |
| GET | `/health` | No | API process health |
| GET | `/health/database` | No | Database connectivity check |

## Authentication

| Method | Endpoint | Auth | Description |
| --- | --- | --- | --- |
| POST | `/auth/register` | No | Create a user and return JWTs |
| POST | `/auth/login` | No | Authenticate and return JWTs |
| POST | `/auth/refresh` | Refresh token | Issue a new access token |
| GET | `/auth/me` | Yes | Get current profile |
| PATCH | `/auth/me` | Yes | Update current profile |

Register request:

```json
{
  "email": "student@example.com",
  "password": "StrongPass123",
  "first_name": "Finance",
  "last_name": "Student"
}
```

Auth response:

```json
{
  "user": {
    "id": "uuid",
    "email": "student@example.com",
    "first_name": "Finance",
    "last_name": "Student",
    "role": "user",
    "is_active": true
  },
  "tokens": {
    "access_token": "...",
    "refresh_token": "...",
    "token_type": "Bearer"
  }
}
```

## User Management

Role-ready routes are available for future admin workflows.

| Method | Endpoint | Auth | Description |
| --- | --- | --- | --- |
| GET | `/users` | Admin | List users |
| POST | `/users` | Admin | Create a user |
| GET | `/users/{user_id}` | Yes | Get a user |
| PATCH | `/users/{user_id}` | Yes | Update a user |
| DELETE | `/users/{user_id}` | Admin | Deactivate a user |

## Accounts

| Method | Endpoint | Auth | Description |
| --- | --- | --- | --- |
| GET | `/accounts` | Yes | List user-owned active accounts |

The first account is provisioned automatically for new users so transactions can
be created from the frontend without copying database IDs.

## Categories

| Method | Endpoint | Auth | Description |
| --- | --- | --- | --- |
| GET | `/categories` | Yes | List categories |
| POST | `/categories` | Yes | Create a category |
| GET | `/categories/{category_id}` | Yes | Get category details |
| PATCH | `/categories/{category_id}` | Yes | Update a category |
| DELETE | `/categories/{category_id}` | Yes | Deactivate a category |

List query parameters:

- `limit`
- `offset`
- `type=income|expense`
- `include_inactive=true|false`

Create request:

```json
{
  "name": "Restaurants",
  "category_type": "expense",
  "color": "#2b7a78",
  "icon": "utensils"
}
```

## Transactions

| Method | Endpoint | Auth | Description |
| --- | --- | --- | --- |
| GET | `/transactions` | Yes | Search and list transactions |
| POST | `/transactions` | Yes | Create a transaction |
| GET | `/transactions/{transaction_id}` | Yes | Get transaction details |
| PATCH | `/transactions/{transaction_id}` | Yes | Update a transaction |
| DELETE | `/transactions/{transaction_id}` | Yes | Delete a transaction |

List query parameters:

- `limit`
- `offset`
- `account_id`
- `category_id`
- `type=income|expense`
- `start_date=YYYY-MM-DD`
- `end_date=YYYY-MM-DD`
- `search`

Create request:

```json
{
  "account_id": "uuid",
  "category_id": "uuid",
  "transaction_type": "expense",
  "amount": "42.50",
  "currency": "USD",
  "occurred_at": "2026-07-15T12:00:00+00:00",
  "description": "Lunch",
  "merchant": "Cafe"
}
```

## Budgets

| Method | Endpoint | Auth | Description |
| --- | --- | --- | --- |
| GET | `/budgets` | Yes | List budgets |
| POST | `/budgets` | Yes | Create a budget |
| GET | `/budgets/{budget_id}` | Yes | Get budget details |
| PATCH | `/budgets/{budget_id}` | Yes | Update a budget |
| DELETE | `/budgets/{budget_id}` | Yes | Deactivate a budget |

Create request:

```json
{
  "category_id": "uuid",
  "name": "Restaurant Budget",
  "amount": "500.00",
  "currency": "USD",
  "period": "monthly",
  "start_date": "2026-07-01",
  "end_date": "2026-07-31"
}
```

## Financial Goals

| Method | Endpoint | Auth | Description |
| --- | --- | --- | --- |
| GET | `/goals` | Yes | List goals |
| POST | `/goals` | Yes | Create a goal |
| GET | `/goals/{goal_id}` | Yes | Get goal details |
| PATCH | `/goals/{goal_id}` | Yes | Update a goal |
| DELETE | `/goals/{goal_id}` | Yes | Cancel a goal |

Create request:

```json
{
  "name": "Emergency Fund",
  "target_amount": "5000.00",
  "current_amount": "1000.00",
  "currency": "USD",
  "target_date": "2026-12-31",
  "priority": "high",
  "status": "active",
  "description": "Build a safety net"
}
```

## Reports

| Method | Endpoint | Auth | Description |
| --- | --- | --- | --- |
| GET | `/reports/summary` | Yes | Financial summary |
| GET | `/reports/monthly?year=2026&month=7` | Yes | Monthly report |
| GET | `/reports/categories` | Yes | Category report |
| GET | `/reports/cash-flow` | Yes | Daily cash-flow report |
| GET | `/reports/budgets?year=2026&month=7` | Yes | Budget performance |
| GET | `/reports/goals` | Yes | Goal progress |
| GET | `/reports/trends?months=6&end_year=2026&end_month=7` | Yes | Spending trends |

Report endpoints return a `report` object with calculated totals, percentages,
and grouped finance data.

## AI Agent

| Method | Endpoint | Auth | Description |
| --- | --- | --- | --- |
| POST | `/ai/chat` | Yes | Non-streaming agent response |
| POST | `/ai/chat/stream` | Yes | SSE streaming agent response |
| GET | `/ai/history?session_id={session_id}` | Yes | Conversation history |
| GET | `/ai/sessions` | Yes | Chat sessions |
| GET | `/ai/tools` | Yes | List available finance agent tools |

Chat request:

```json
{
  "message": "Did I spend more than my restaurant budget this month?",
  "session_id": null
}
```

SSE stream events:

```text
event: session
data: {"session_id": "..."}

event: tool_call
data: {"name": "analyze_budget", "arguments": {...}, "result": {...}}

event: message
data: {"content": "You are over budget by ..."}

event: done
data: {"session_id": "..."}
```

When `GEMINI_API_KEY` is not configured, the agent returns a safe message
instead of failing.
