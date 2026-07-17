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

Full project documentation, API documentation, ERD, and final verification notes will be completed in Milestone 8.
