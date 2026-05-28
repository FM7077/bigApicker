# Development Notes

## Phase Order

1. Confirm product boundaries, data sources, and GPT OAuth.
2. Build backend skeleton and mock APIs.
3. Build frontend workbench against mock APIs.
4. Connect frontend/backend locally and through Docker Compose.
5. Replace mock data with AkShare-backed SQLite data.

## Useful Commands

```bash
python -m compileall backend/app
cd backend && uvicorn app.main:app --reload --port 8000
cd frontend && npm run dev
docker compose up --build
```
