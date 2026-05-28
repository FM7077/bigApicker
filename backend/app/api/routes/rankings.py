from datetime import date as date_type

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.schemas.stock import StockRankingItem
from app.services.mock_data import RANKINGS
from app.services.ranking_service import rankings_from_db

router = APIRouter()


@router.get("", response_model=list[StockRankingItem])
def rankings(
    date: str | None = None,
    pool: str = "strong",
    min_score: float = Query(default=0, ge=0, le=100),
    sector: str | None = None,
    concept: str | None = None,
    grade: str | None = None,
    keyword: str | None = None,
    exclude_st: bool = True,
    exclude_risk: bool = True,
    sort_by: str = "total_score",
    db: Session = Depends(get_db),
) -> list[dict]:
    trade_date = date_type.fromisoformat(date) if date else date_type.today()
    db_items = rankings_from_db(
        db,
        trade_date,
        pool=pool,
        min_score=min_score,
        sector=sector,
        concept=concept,
        grade=grade,
        keyword=keyword,
        exclude_st=exclude_st,
        exclude_risk=exclude_risk,
        sort_by=sort_by,
    )
    if db_items:
        return db_items
    if not settings.allow_mock_data:
        return []

    items = [item for item in RANKINGS if item["total_score"] >= min_score]
    if pool == "limit_up":
        items = [item for item in items if item.get("first_limit_time")]
    if sector:
        items = [item for item in items if item["sector"] == sector]
    if concept:
        items = [item for item in items if concept in item.get("concepts", [])]
    if grade:
        items = [item for item in items if item["grade"] == grade]
    if keyword:
        lowered = keyword.lower()
        items = [item for item in items if lowered in item["code"].lower() or lowered in item["name"].lower()]
    if sort_by in {"auction", "theme", "limit_up", "volume_price", "sector", "capital"}:
        items = sorted(items, key=lambda row: row["factors"].get(sort_by, 0), reverse=True)
    return items
