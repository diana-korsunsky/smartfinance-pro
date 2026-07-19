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

## Backend Tests

```bash
docker compose exec backend python -m unittest discover -s tests
```

Full project documentation, API documentation, ERD, and final verification notes will be completed in Milestone 8.
