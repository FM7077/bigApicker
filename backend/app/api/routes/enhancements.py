from datetime import date as date_type

from fastapi import APIRouter, Depends
from fastapi.responses import Response
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.services.enhancements import (
    load_notifications,
    load_scoring_weights,
    load_watchlist,
    rankings_to_csv,
    save_notifications,
    save_scoring_weights,
    save_watchlist,
)
from app.services.ranking_service import rankings_from_db

router = APIRouter()


class WeightPayload(BaseModel):
    weights: dict[str, float]


class WatchlistPayload(BaseModel):
    codes: list[str]


class NotificationPayload(BaseModel):
    telegram_bot_token: str | None = None
    telegram_chat_id: str | None = None
    wechat_webhook: str | None = None
    email_to: str | None = None


@router.get("/settings/scoring")
def get_scoring_settings() -> dict:
    return {"weights": load_scoring_weights()}


@router.put("/settings/scoring")
def update_scoring_settings(payload: WeightPayload) -> dict:
    return {"weights": save_scoring_weights(payload.weights)}


@router.get("/watchlist")
def get_watchlist() -> dict:
    return {"codes": load_watchlist()}


@router.put("/watchlist")
def update_watchlist(payload: WatchlistPayload) -> dict:
    return {"codes": save_watchlist(payload.codes)}


@router.get("/export/rankings.csv")
def export_rankings(date: str | None = None, db: Session = Depends(get_db)) -> Response:
    trade_date = date_type.fromisoformat(date) if date else date_type.today()
    rows = rankings_from_db(db, trade_date)
    csv_text = rankings_to_csv(rows)
    return Response(
        content=csv_text,
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": "attachment; filename=rankings.csv"},
    )


@router.get("/notifications")
def get_notifications() -> dict:
    config = load_notifications()
    redacted = {key: ("***" if value else "") for key, value in config.items()}
    return {"config": redacted}


@router.put("/notifications")
def update_notifications(payload: NotificationPayload) -> dict:
    config = save_notifications(payload.model_dump(exclude_none=True))
    return {"config": {key: ("***" if value else "") for key, value in config.items()}}


@router.post("/notifications/test")
def test_notifications() -> dict:
    config = load_notifications()
    enabled = [key for key, value in config.items() if value]
    return {"sent": False, "enabled_channels": enabled, "message": "Notification adapters are configured as placeholders."}


@router.get("/backtest/summary")
def backtest_summary(db: Session = Depends(get_db)) -> dict:
    # Lightweight placeholder until real historical replay is added.
    return {
        "trades": 0,
        "win_rate": 0,
        "max_drawdown": 0,
        "message": "Backtest module placeholder is ready; historical replay will be implemented after more data is collected.",
    }


@router.get("/history/compare")
def history_compare(
    left_date: str | None = None,
    right_date: str | None = None,
    db: Session = Depends(get_db),
) -> dict:
    left = date_type.fromisoformat(left_date) if left_date else date_type.today()
    right = date_type.fromisoformat(right_date) if right_date else date_type.today()
    left_rows = rankings_from_db(db, left)
    right_rows = rankings_from_db(db, right)
    right_by_code = {row["code"]: row for row in right_rows}
    changes = []
    for row in left_rows:
        other = right_by_code.get(row["code"])
        if other:
            changes.append(
                {
                    "code": row["code"],
                    "name": row["name"],
                    "left_score": row["total_score"],
                    "right_score": other["total_score"],
                    "score_change": round(other["total_score"] - row["total_score"], 1),
                }
            )
    return {"left_date": left.isoformat(), "right_date": right.isoformat(), "changes": changes}


@router.get("/strategy/stats")
def strategy_stats(db: Session = Depends(get_db)) -> dict:
    return {
        "ranking_days": 1,
        "tracked_candidates": len(load_watchlist()),
        "avg_score": 0,
        "message": "Strategy statistics placeholder is ready.",
    }
