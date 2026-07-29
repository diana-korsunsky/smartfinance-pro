# Setup Guide

## Prerequisites

- Docker Desktop
- Git
- Optional: Gemini API key from Google AI Studio

No local Python or Node installation is required for the Docker workflow.

## First Run

From the project root:

```powershell
copy .env.example .env
docker compose up --build
```

Open:

```text
http://localhost:5173
```

The backend starts on:

```text
http://localhost:5000
```

## Environment Variables

The application reads configuration from `.env`.

Important values:

| Variable | Purpose |
| --- | --- |
| `APP_ENV` | Runtime environment name |
| `SECRET_KEY` | Flask secret key |
| `JWT_SECRET_KEY` | JWT signing secret |
| `DATABASE_URL` | SQLAlchemy database URL |
| `POSTGRES_DB` | PostgreSQL database name |
| `POSTGRES_USER` | PostgreSQL username |
| `POSTGRES_PASSWORD` | PostgreSQL password |
| `GEMINI_API_KEY` | Optional Gemini key for real AI responses |
| `GEMINI_MODEL` | Gemini model name |
| `VITE_API_BASE_URL` | Frontend REST API base URL |
| `VITE_SSE_URL` | Frontend AI stream endpoint |

Do not commit `.env`. It is intentionally ignored by Git.

## Gemini Setup

The project works without Gemini configured, but the assistant returns a safe
configuration message.

To enable real AI responses:

```env
GEMINI_API_KEY=your_key_here
GEMINI_MODEL=gemini-3.5-flash-lite
```

Then restart the backend:

```powershell
docker compose restart backend
```

## Database Commands

Check migration version:

```powershell
docker compose exec backend flask --app wsgi:app db current
```

Run seed data:

```powershell
docker compose exec backend flask --app wsgi:app seed demo-data
```

The backend also upgrades and seeds automatically when started through
Docker Compose.

## Verification Commands

Run these before submitting:

```powershell
docker compose config --quiet
docker compose exec backend flask --app wsgi:app db current
docker compose exec backend python -m unittest discover -s tests
docker compose exec frontend npm run build
```

Health checks:

```text
http://localhost:5000/api/v1/health
http://localhost:5000/api/v1/health/database
http://localhost:5173
```

Expected result:

- Docker Compose config exits with no output.
- Alembic reports migration `20260715_0001`.
- Backend tests pass.
- Frontend production build passes.
- Health endpoints return `ok`.
- Frontend opens at `localhost:5173`.

## Useful Development Commands

Stop containers:

```powershell
docker compose down
```

Restart only backend:

```powershell
docker compose restart backend
```

Restart only frontend:

```powershell
docker compose restart frontend
```

View logs:

```powershell
docker compose logs backend --tail 100
docker compose logs frontend --tail 100
```
