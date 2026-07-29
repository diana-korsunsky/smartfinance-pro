# Demo Guide

Use this guide to present the project and demonstrate the agentic workflow.

## Before The Demo

Start the project:

```powershell
docker compose up
```

Open the frontend:

```text
http://localhost:5173
```

Use the seeded demo account or register a new user from the UI.

For live Gemini responses, add a real key to `.env`:

```env
GEMINI_API_KEY=your_key_here
GEMINI_MODEL=gemini-3.5-flash-lite
```

Restart the backend after editing `.env`:

```powershell
docker compose restart backend
```

## Quick Technical Checks

Run these before showing the project:

```powershell
docker compose config --quiet
docker compose exec backend flask --app wsgi:app db current
docker compose exec backend python -m unittest discover -s tests
docker compose exec frontend npm run build
```

Expected:

- Migration version `20260715_0001`.
- All backend tests pass.
- Frontend build passes.

## Suggested Presentation Flow

1. Show the README checklist and ERD.
2. Open the frontend dashboard.
3. Show transactions, budgets, goals, and reports.
4. Open the AI chat page.
5. Ask an agentic question that requires several tools.

## Multi-Step Agent Scenario

Ask:

```text
Did I spend more than my restaurant budget this month, and what should I change next month?
```

Expected agent behavior:

1. Search or analyze the relevant monthly budget.
2. Retrieve category spending for restaurant or dining transactions.
3. Compare actual spending against the budget.
4. Generate a practical recommendation.

This demonstrates a chain of at least three tool-backed reasoning steps.

## Broad Analysis Scenario

Ask:

```text
What are my biggest expenses in the last six months and how can I save money?
```

Expected agent behavior:

1. Retrieve spending trends.
2. Calculate category statistics.
3. Identify high-spending areas.
4. Return personalized recommendations.

## Tool Contract Endpoint

After logging in, the backend exposes the tool contract for review:

```text
GET /api/v1/ai/tools
```

This endpoint returns the agent tool names, descriptions, and parameter schemas.
