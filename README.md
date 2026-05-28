# BigAPicker

A personal A-share limit-up and strong-stock screening workbench.

## Current Scope

- FastAPI backend with SQLite.
- Next.js frontend dashboard.
- AkShare-backed sync flow with optional mock data for UI development.
- Hermes ingest API for letting an external agent handle screening and GPT analysis.
- Data provider abstraction with AkShare/BaoStock/Tushare placeholders.
- GPT provider abstraction with ChatGPT Plus OAuth as the preferred personal-use path and OpenAI API Key as fallback.

This project is for quantitative-assisted analysis only and does not provide investment advice or automated trading.

## Local Development

Backend:

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Sync market data and calculate scores:

```bash
cd backend
.venv\Scripts\activate
python -m app.jobs.sync_market_data
```

Manual API triggers:

```bash
curl -X POST "http://localhost:8000/api/jobs/sync-market-data"
curl -X POST "http://localhost:8000/api/jobs/calculate-scores"
```

Hermes ingest:

```bash
curl -X POST "http://localhost:8000/api/ingest/hermes/rankings" \
  -H "Content-Type: application/json" \
  -H "X-Hermes-Token: $HERMES_INGEST_TOKEN" \
  -d @hermes-rankings.json
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

Build frontend into backend static files:

```powershell
.\scripts\build-static.ps1
```

After that, starting only the backend serves both the UI and API at http://localhost:8000.

Docker:

```bash
.\scripts\build-static.ps1
docker compose up --build
```

Open:

- App: http://localhost:8000
- Backend docs: http://localhost:8000/docs

See [deployment.md](docs/deployment.md) for the single-service deployment flow.

Quality checks:

```bash
cd backend
python -m unittest app.tests.test_normalizer app.tests.test_scoring app.tests.test_scheduler app.tests.test_api

cd ../frontend
npm run smoke
npm run typecheck
npm run build
```

## Data And Auth

- SQLite data lives under `data/`.
- ChatGPT Plus OAuth token files live under `data/auth/`.
- Both are ignored by Git.
- `ALLOW_MOCK_DATA=false` is the default. Set it to `true` only when you want demo/fallback data for UI testing.
- `HERMES_INGEST_TOKEN` protects the Hermes write API when set.
- See [hermes-ingest.md](docs/hermes-ingest.md) and [hermes-prompt.md](docs/hermes-prompt.md).
