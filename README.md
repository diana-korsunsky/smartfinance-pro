# SmartFinance Pro

Production-oriented university project for an AI Agents in Python course.

This repository is built in 8 milestones.

Milestone 1 provides the runnable foundation:

- Flask backend with clean architecture folders
- Environment-based configuration
- PostgreSQL connection setup
- Centralized error handling
- Structured logging baseline
- Docker and Docker Compose
- React + TypeScript frontend shell

Milestone 2 adds the database layer:

- SQLAlchemy models for users, accounts, categories, transactions, budgets, goals, and conversation history
- Foreign keys, constraints, indexes, and relationships
- Alembic/Flask-Migrate migration setup
- Idempotent demo seed data

Milestone 3 adds authentication and user management:

- Public registration and login endpoints
- JWT access and refresh tokens
- bcrypt password hashing
- Protected profile routes
- Role-ready user administration routes
- Validation, repository layer, service layer, and focused backend tests

Milestone 4 adds finance resource management:

- Authenticated CRUD APIs for transactions, categories, budgets, and financial goals
- Request validation with marshmallow schemas
- User ownership checks for finance data
- Repository and service layers for business logic
- Account balance updates when transactions change
- Focused API tests for finance workflows

Milestone 5 adds reporting and analytics:

- Monthly financial reports with income, expenses, savings rate, and top expenses
- Category spending reports
- Cash-flow reports with daily income and expense movement
- Budget performance calculations
- Financial goal progress reports
- Spending trend analysis across rolling month windows

Milestone 6 adds the autonomous finance agent:

- Gemini function-calling integration through the Google Gen AI SDK
- User-scoped finance tools for transactions, reports, budgets, goals, and forecasts
- Multi-step tool execution loop controlled by the model
- Conversation memory stored in PostgreSQL
- AI chat, chat history, sessions, and SSE streaming endpoints

Milestone 7 adds the React client application:

- Login and registration screens backed by JWT authentication
- Authenticated dashboard with summary metrics, recent activity, budgets, and goals
- Transaction, category, budget, and goal management pages
- Report views for monthly performance, category spending, top expenses, budgets, and trends
- AI chat workspace with POST-based SSE streaming and visible tool-call traces
- Typed frontend services, shared auth state, reusable components, and responsive styling

## Run The Project

1. Copy `.env.example` to `.env` and adjust values if needed.
2. Start the stack:

```bash
docker compose up --build
```

3. Open the frontend at `http://localhost:5173`.
4. Backend health endpoints:

- `http://localhost:5000/api/v1/health`
- `http://localhost:5000/api/v1/health/database`

The backend automatically runs database migrations and seeds demo data when it starts.

## Database Commands

Run these from the project root while the containers are running:

```bash
docker compose exec backend flask --app wsgi:app db current
docker compose exec backend flask --app wsgi:app seed demo-data
```

## Authentication Endpoints

- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`
- `POST /api/v1/auth/refresh`
- `GET /api/v1/auth/me`
- `PATCH /api/v1/auth/me`

## User Management Endpoints

- `POST /api/v1/users`
- `GET /api/v1/users`
- `GET /api/v1/users/{user_id}`
- `PATCH /api/v1/users/{user_id}`
- `DELETE /api/v1/users/{user_id}`

## Finance Endpoints

- `POST /api/v1/categories`
- `GET /api/v1/categories`
- `GET /api/v1/categories/{category_id}`
- `PATCH /api/v1/categories/{category_id}`
- `DELETE /api/v1/categories/{category_id}`
- `POST /api/v1/transactions`
- `GET /api/v1/transactions`
- `GET /api/v1/transactions/{transaction_id}`
- `PATCH /api/v1/transactions/{transaction_id}`
- `DELETE /api/v1/transactions/{transaction_id}`
- `POST /api/v1/budgets`
- `GET /api/v1/budgets`
- `GET /api/v1/budgets/{budget_id}`
- `PATCH /api/v1/budgets/{budget_id}`
- `DELETE /api/v1/budgets/{budget_id}`
- `POST /api/v1/goals`
- `GET /api/v1/goals`
- `GET /api/v1/goals/{goal_id}`
- `PATCH /api/v1/goals/{goal_id}`
- `DELETE /api/v1/goals/{goal_id}`

## Report Endpoints

- `GET /api/v1/reports/summary`
- `GET /api/v1/reports/monthly?year=2026&month=7`
- `GET /api/v1/reports/categories?start_date=2026-07-01&end_date=2026-07-31&type=expense`
- `GET /api/v1/reports/cash-flow?start_date=2026-07-01&end_date=2026-07-31`
- `GET /api/v1/reports/budgets?year=2026&month=7`
- `GET /api/v1/reports/goals`
- `GET /api/v1/reports/trends?months=6&end_year=2026&end_month=7`

## AI Agent Endpoints

- `POST /api/v1/ai/chat`
- `POST /api/v1/ai/chat/stream`
- `GET /api/v1/ai/history?session_id={session_id}`
- `GET /api/v1/ai/sessions`

## Frontend Checks

```bash
docker compose exec frontend npm run build
```

## Backend Tests

```bash
docker compose exec backend python -m unittest discover -s tests
```

Full project documentation, API documentation, ERD, and final verification notes will be completed in Milestone 8.
