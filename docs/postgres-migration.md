# PostgreSQL Migration Plan

SQLite is the default for personal use. Upgrade to PostgreSQL when write volume, concurrent access, or long-term historical queries become uncomfortable.

## Steps

1. Add a `postgres` service to `docker-compose.yml`.
2. Change `DATABASE_URL` to `postgresql+psycopg://user:password@postgres:5432/bigapicker`.
3. Add `psycopg[binary]` to backend requirements.
4. Run `alembic upgrade head`.
5. Export SQLite data and import into PostgreSQL with a one-off migration script.

## Notes

- Keep SQLAlchemy models database-neutral.
- Avoid SQLite-only SQL in services.
- Back up `data/bigapicker.sqlite3` before migrating.
