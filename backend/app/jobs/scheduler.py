from datetime import date, datetime, time

from apscheduler.schedulers.background import BackgroundScheduler
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import SessionLocal
from app.core.logging import get_logger
from app.models.analysis import JobRun
from app.models.market_data import TradingDay
from app.services.scoring.service import calculate_and_store_scores
from app.services.sync_service import MarketSyncService

logger = get_logger(__name__)


def is_trading_day(db: Session, day: date | None = None) -> bool:
    target = day or date.today()
    row = db.get(TradingDay, target)
    if row:
        return row.is_open
    return target.weekday() < 5


def is_trading_time(now: datetime | None = None) -> bool:
    current = now or datetime.now()
    morning = time(9, 25) <= current.time() <= time(11, 35)
    afternoon = time(13, 0) <= current.time() <= time(15, 5)
    return morning or afternoon


def run_with_log(job_name: str, fn) -> dict:
    db = SessionLocal()
    job = JobRun(job_name=job_name, status="running", provider="scheduler", started_at=datetime.utcnow())
    db.add(job)
    db.commit()
    db.refresh(job)
    try:
        result = fn(db)
        job.status = "success"
        job.message = f"{job_name} completed"
        job.stats = result if isinstance(result, dict) else {"result": result}
        return job.stats
    except Exception as exc:
        logger.exception("%s failed", job_name)
        job.status = "failed"
        job.message = str(exc)
        job.stats = {}
        return {"error": str(exc)}
    finally:
        job.finished_at = datetime.utcnow()
        db.commit()
        db.close()


def pre_market_job() -> dict:
    def _run(db: Session) -> dict:
        today = date.today()
        service = MarketSyncService(db)
        return {
            "trading_days": service.sync_trading_calendar(today),
            "stocks": service.sync_stock_list(),
        }

    return run_with_log("pre_market_job", _run)


def intraday_job() -> dict:
    def _run(db: Session) -> dict:
        today = date.today()
        if not is_trading_day(db, today):
            return {"skipped": "not trading day"}
        if not is_trading_time():
            return {"skipped": "outside trading time"}
        service = MarketSyncService(db)
        snapshot = service.sync_market_snapshot(today)
        score_count = calculate_and_store_scores(db, today)
        return {"snapshot": snapshot, "score_count": score_count}

    return run_with_log("intraday_job", _run)


def post_market_job() -> dict:
    def _run(db: Session) -> dict:
        today = date.today()
        if not is_trading_day(db, today):
            return {"skipped": "not trading day"}
        service = MarketSyncService(db)
        snapshot = service.sync_market_snapshot(today)
        score_count = calculate_and_store_scores(db, today)
        return {"snapshot": snapshot, "score_count": score_count}

    return run_with_log("post_market_job", _run)


def create_scheduler() -> BackgroundScheduler:
    scheduler = BackgroundScheduler(timezone="Asia/Shanghai")
    scheduler.add_job(pre_market_job, "cron", day_of_week="mon-fri", hour=8, minute=55, id="pre_market")
    scheduler.add_job(intraday_job, "cron", day_of_week="mon-fri", hour="9-14", minute="*/10", id="intraday")
    scheduler.add_job(post_market_job, "cron", day_of_week="mon-fri", hour=15, minute=15, id="post_market")
    return scheduler


def start_scheduler_if_enabled() -> BackgroundScheduler | None:
    if not settings.enable_scheduler:
        return None
    scheduler = create_scheduler()
    scheduler.start()
    logger.info("Scheduler started")
    return scheduler
