from datetime import date as date_type

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.models.market_data import LimitUpPool, RealtimeQuote
from app.schemas.market import MarketOverview
from app.services.mock_data import get_overview

router = APIRouter()


@router.get("/overview", response_model=MarketOverview)
def overview(date: str | None = None, db: Session = Depends(get_db)) -> dict:
    if settings.allow_mock_data:
        data = get_overview()
        if date:
            data["trade_date"] = date
        return data

    trade_date = date_type.fromisoformat(date) if date else date_type.today()
    quotes = db.query(RealtimeQuote).all()
    limit_up_count = db.query(LimitUpPool).filter(LimitUpPool.trade_date == trade_date).count()
    break_count = (
        db.query(func.count(LimitUpPool.id))
        .filter(LimitUpPool.trade_date == trade_date, LimitUpPool.break_limit_count > 0)
        .scalar()
        or 0
    )
    updated_at = db.query(func.max(RealtimeQuote.updated_at)).scalar()
    total_amount = sum((row.amount or 0) for row in quotes)
    up_count = sum(1 for row in quotes if (row.pct_change or 0) > 0)
    down_count = sum(1 for row in quotes if (row.pct_change or 0) < 0)

    return {
        "trade_date": trade_date.isoformat(),
        "status": "ready" if quotes else "empty",
        "updated_at": updated_at.isoformat(sep=" ") if updated_at else "",
        "up_count": up_count,
        "down_count": down_count,
        "limit_up_count": limit_up_count,
        "limit_down_count": 0,
        "break_limit_rate": round(break_count / limit_up_count * 100, 2) if limit_up_count else 0,
        "total_amount_billion": round(total_amount / 100000000, 2),
        "data_status": "db" if quotes else "empty",
    }
