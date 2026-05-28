from datetime import date as date_type

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.schemas.stock import StockDetail, StockRankingItem
from app.services.mock_data import get_detail, get_stock
from app.services.ranking_service import get_stock_detail_from_db

router = APIRouter()


@router.get("/{code}", response_model=StockDetail)
def stock_detail(code: str, date: str | None = None, db: Session = Depends(get_db)) -> dict:
    trade_date = date_type.fromisoformat(date) if date else date_type.today()
    db_item = get_stock_detail_from_db(db, code, trade_date)
    if db_item:
        return db_item
    if not settings.allow_mock_data:
        raise HTTPException(status_code=404, detail="Stock not found")
    item = get_detail(code)
    if not item:
        raise HTTPException(status_code=404, detail="Stock not found")
    return item


@router.get("/{code}/scores", response_model=StockRankingItem)
def stock_scores(code: str, date: str | None = None, db: Session = Depends(get_db)) -> dict:
    trade_date = date_type.fromisoformat(date) if date else date_type.today()
    db_item = get_stock_detail_from_db(db, code, trade_date)
    if db_item:
        return db_item
    if not settings.allow_mock_data:
        raise HTTPException(status_code=404, detail="Stock not found")
    item = get_stock(code)
    if not item:
        raise HTTPException(status_code=404, detail="Stock not found")
    return item
