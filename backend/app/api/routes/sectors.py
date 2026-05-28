from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.models.market_data import Sector, StockSector
from app.schemas.market import SectorHeat
from app.services.mock_data import SECTORS

router = APIRouter()


@router.get("/hot", response_model=list[SectorHeat])
def hot_sectors(date: str | None = None, db: Session = Depends(get_db)) -> list[dict]:
    rows = db.query(Sector).order_by(Sector.heat_score.desc().nullslast()).limit(12).all()
    if rows:
        return [
            {
                "name": row.name,
                "pct_change": row.pct_change or 0,
                "heat_score": row.heat_score or 0,
                "limit_up_count": 0,
                "stock_count": db.query(StockSector).filter(StockSector.sector_id == row.id).count(),
            }
            for row in rows
        ]
    return SECTORS if settings.allow_mock_data else []
