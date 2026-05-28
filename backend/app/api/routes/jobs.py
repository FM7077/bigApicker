from datetime import date as date_type

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.analysis import JobRun
from app.jobs.scheduler import intraday_job, is_trading_day, post_market_job, pre_market_job
from app.services.scoring.service import calculate_and_store_scores
from app.services.sync_service import MarketSyncService

router = APIRouter()


@router.post("/sync-market-data")
def sync_market_data(date: str | None = None, db: Session = Depends(get_db)) -> dict:
    trade_date = date_type.fromisoformat(date) if date else date_type.today()
    service = MarketSyncService(db)
    stock_count = service.sync_stock_list()
    calendar_count = service.sync_trading_calendar(trade_date)
    snapshot = service.sync_market_snapshot(trade_date)
    return {"stock_count": stock_count, "calendar_count": calendar_count, "snapshot": snapshot}


@router.post("/calculate-scores")
def calculate_scores(date: str | None = None, db: Session = Depends(get_db)) -> dict:
    trade_date = date_type.fromisoformat(date) if date else date_type.today()
    count = calculate_and_store_scores(db, trade_date)
    return {"score_count": count, "trade_date": trade_date.isoformat()}


@router.get("/runs")
def job_runs(db: Session = Depends(get_db)) -> list[dict]:
    rows = db.query(JobRun).order_by(JobRun.started_at.desc()).limit(50).all()
    return [
        {
            "id": row.id,
            "job_name": row.job_name,
            "status": row.status,
            "provider": row.provider,
            "started_at": row.started_at.isoformat(),
            "finished_at": row.finished_at.isoformat() if row.finished_at else None,
            "message": row.message,
            "stats": row.stats,
        }
        for row in rows
    ]


@router.get("/trading-day")
def trading_day(date: str | None = None, db: Session = Depends(get_db)) -> dict:
    target = date_type.fromisoformat(date) if date else date_type.today()
    return {"date": target.isoformat(), "is_trading_day": is_trading_day(db, target)}


@router.post("/pre-market")
def run_pre_market() -> dict:
    return pre_market_job()


@router.post("/intraday")
def run_intraday() -> dict:
    return intraday_job()


@router.post("/post-market")
def run_post_market() -> dict:
    return post_market_job()
