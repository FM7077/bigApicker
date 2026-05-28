# Quality Check Notes

## Completed Checks

- Backend API smoke tests cover health, docs, market overview, rankings, settings, watchlist, CSV export, and job logs.
- Scoring engine unit tests cover grade boundaries and strong-stock scoring behavior.
- Data normalizer unit tests cover code/date/number conversion.
- Frontend smoke test checks that the main workbench and detail/settings components exist.
- `npm run typecheck` and `npm run build` validate the static frontend.

## UI Checks

- Mobile layout uses responsive grids and horizontal table scrolling.
- Ranking table has a fixed minimum width and overflow container.
- Loading, empty, and request-error states exist on the dashboard and detail page.

## Docker Check

`docker compose config` is valid. Full cold-start verification depends on Docker Desktop running in the local environment.
