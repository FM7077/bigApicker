# Deployment

BigAPicker currently deploys as a single backend service. The frontend is statically exported and copied into `backend/static`, then FastAPI serves both the UI and `/api/*`.

## Build Static Frontend

```powershell
.\scripts\build-static.ps1
```

This runs `npm run build` in `frontend/` and copies `frontend/out` into `backend/static`.

## Run Locally

```powershell
cd backend
.\.venv\Scripts\activate
alembic upgrade head
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open:

```text
http://127.0.0.1:8000
http://127.0.0.1:8000/docs
```

## Docker Compose

```powershell
.\scripts\build-static.ps1
docker compose up --build -d
```

The Compose stack exposes only one service:

- `backend`: FastAPI, API routes, static frontend, SQLite data volume.

SQLite, OAuth tokens, watchlists, and local config persist under:

```text
data/
```

## Environment

Copy `.env.example` to `.env` and edit as needed.

Important options:

- `APP_PASSWORD`: set this to enable simple password protection.
- `ENABLE_SCHEDULER`: set to `true` to run APScheduler jobs inside the backend process.
- `CODEX_OAUTH_TOKEN_PATH`: defaults to `/app/data/auth/codex-oauth.json` in Docker.

## Notes

- There is no separate frontend container.
- Re-run `scripts/build-static.ps1` after frontend changes.
- Run `docker compose config` to validate Compose without starting Docker containers.
