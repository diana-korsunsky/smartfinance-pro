# SmartFinance Pro

Production-oriented university project for an AI Agents in Python course.

This repository is built in 8 milestones. Milestone 1 provides the runnable foundation:

- Flask backend with clean architecture folders
- Environment-based configuration
- PostgreSQL connection setup
- Centralized error handling
- Structured logging baseline
- Docker and Docker Compose
- React + TypeScript frontend shell

## Run Milestone 1

1. Copy `.env.example` to `.env` and adjust values if needed.
2. Start the stack:

```bash
docker compose up --build
```

3. Open the frontend at `http://localhost:5173`.
4. Backend health endpoints:

- `http://localhost:5000/api/v1/health`
- `http://localhost:5000/api/v1/health/database`

Full project documentation, API documentation, ERD, and final verification notes will be completed in Milestone 8.
