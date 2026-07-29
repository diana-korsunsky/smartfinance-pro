# Submission Checklist

Use this checklist before sending the GitHub repository link.

## Repository

- Confirm all group members are listed in the course submission form.
- Confirm GitHub collaborators have access to the repository if required.
- Confirm the repository is public or shared according to the course rules.
- Confirm `.env` is not committed.
- Confirm the latest milestone changes are pushed.

Helpful Git checks:

```powershell
git status
git log --oneline --decorate --max-count 10
git log --format="%h %an <%ae> %s" --max-count 10
```

## Required Technical Checks

Run from the project root:

```powershell
docker compose config --quiet
docker compose exec backend flask --app wsgi:app db current
docker compose exec backend python -m unittest discover -s tests
docker compose exec frontend npm run build
```

Expected results:

- Docker Compose config exits with no output.
- Migration version is `20260715_0001`.
- Backend tests pass.
- Frontend build passes.

## Browser Checks

Open:

```text
http://localhost:5173
http://localhost:5000/api/v1/health
http://localhost:5000/api/v1/health/database
```

Expected results:

- Frontend loads.
- Backend health returns `status: ok`.
- Database health returns `database: available`.

## AI Demo Checks

For live AI responses, set:

```env
GEMINI_API_KEY=your_key_here
GEMINI_MODEL=gemini-3.5-flash-lite
```

Then restart:

```powershell
docker compose restart backend
```

Recommended demo question:

```text
Did I spend more than my restaurant budget this month, and what should I change next month?
```

This should demonstrate budget analysis, transaction/category retrieval, and a
recommendation generated from the results.

## What To Show The Reviewer

- README grading checklist.
- ERD in the README or `docs/ERD.md`.
- `docs/API.md` for endpoint coverage.
- `docs/DEMO_GUIDE.md` for the multi-step agent scenario.
- `/api/v1/ai/tools` response to show the Function Tools contract.
- Passing backend tests and frontend build.
