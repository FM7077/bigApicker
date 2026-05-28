# Redis Queue Upgrade Plan

The current scheduler runs in the FastAPI process. Add Redis when data sync and LLM jobs need stronger isolation.

## Suggested Shape

- `redis`: broker/cache.
- `worker`: runs sync, scoring, and LLM jobs.
- `backend`: serves UI/API only.

## Candidate Libraries

- Celery for mature queueing.
- RQ for simple Python jobs.
- APScheduler can remain for cron-style triggers and enqueue work.

## First Jobs To Move

- AkShare market sync.
- Score calculation.
- GPT analysis generation.
- Notification delivery.
