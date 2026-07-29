# Architecture

SmartFinance Pro is a personal finance platform built as a clean Flask API,
PostgreSQL data model, autonomous Gemini-powered finance agent, and React
TypeScript client.

## System Overview

```mermaid
flowchart LR
    User["User"] --> React["React TypeScript Client"]
    React --> API["Flask REST API"]
    React --> SSE["AI Chat SSE Stream"]
    SSE --> API
    API --> Services["Service Layer"]
    Services --> Repositories["Repository Layer"]
    Repositories --> PostgreSQL["PostgreSQL"]
    Services --> Agent["Finance Agent"]
    Agent --> Tools["Function Tools"]
    Agent --> Gemini["Gemini API"]
    Tools --> Services
```

## Backend Layers

The backend follows a clean architecture style with explicit boundaries.

| Layer | Folder | Responsibility |
| --- | --- | --- |
| API routes | `backend/app/api` | Blueprint registration and route ownership |
| Controllers | `backend/app/controllers` | HTTP request/response orchestration |
| Schemas | `backend/app/schemas` | Marshmallow validation and serialization |
| Services | `backend/app/services` | Business rules, transactions, ownership checks |
| Repositories | `backend/app/repositories` | Database queries and persistence |
| Models | `backend/app/models` | SQLAlchemy ORM entities and relationships |
| Agents | `backend/app/agents` | Gemini integration and agent orchestration |
| Tools | `backend/app/tools` | Independent finance functions callable by Gemini |
| Middleware | `backend/app/middleware` | Authentication and centralized error handling |
| Security | `backend/app/security` | JWT and bcrypt password hashing |

## Key Design Choices

- Application factory pattern with `create_app`.
- Environment-driven configuration through `.env`.
- SQLAlchemy ORM and Alembic migrations.
- Repository pattern for persistence access.
- Service layer for business logic and authorization checks.
- Marshmallow schemas for validation.
- JWT authentication with role-ready user records.
- bcrypt password hashing.
- Centralized JSON error responses.
- Server Sent Events for streaming AI responses.
- Gemini function calling through independent finance tools.

## Agent Workflow

The finance agent is not a hardcoded chatbot. It exposes function tools to
Gemini and lets the model choose which tools to execute.

```mermaid
sequenceDiagram
    participant User
    participant React
    participant Flask
    participant Agent
    participant Gemini
    participant Tools
    participant DB as PostgreSQL

    User->>React: Ask finance question
    React->>Flask: POST /api/v1/ai/chat/stream
    Flask->>Agent: Run with user context and history
    Agent->>Gemini: Messages + function declarations
    Gemini-->>Agent: Function call request
    Agent->>Tools: Execute selected tool
    Tools->>DB: Read or update finance data
    DB-->>Tools: Results
    Tools-->>Agent: Tool output
    Agent->>Gemini: Function response
    Gemini-->>Agent: Final natural-language answer
    Agent->>DB: Store conversation history
    Flask-->>React: SSE chunks
```

## Agent Tools

The project includes more than ten independent tools:

- `create_transaction`
- `update_transaction`
- `delete_transaction`
- `search_transactions`
- `calculate_balance`
- `analyze_budget`
- `generate_monthly_report`
- `create_goal`
- `compare_monthly_spending`
- `category_statistics`
- `forecast_monthly_expenses`
- `detect_overspending`

## Frontend Structure

The React client is organized by reusable UI, pages, hooks, services, types,
and utilities.

| Folder | Responsibility |
| --- | --- |
| `frontend/src/components` | Shared visual components |
| `frontend/src/pages` | Application pages and workflows |
| `frontend/src/hooks` | Shared React state, including authentication |
| `frontend/src/services` | Typed API client and SSE parser |
| `frontend/src/types` | Shared TypeScript API models |
| `frontend/src/utils` | Formatting helpers |

## Production Readiness Notes

This project is structured for a university final project and local Docker
deployment. For a real production deployment, the next steps would be:

- Replace Flask development server with Gunicorn or uWSGI.
- Use managed PostgreSQL with backups.
- Add HTTPS at the reverse proxy or platform level.
- Store secrets in a managed secret store.
- Add CI for backend tests, frontend build, linting, and Docker builds.
- Add observability, metrics, and structured request logging.
