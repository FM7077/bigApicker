from datetime import date

from sqlalchemy.orm import Session

from app.models.market_data import LimitUpPool, RealtimeQuote, Sector, StockSector
from app.models.score import ScoreFactor, StockScore
from app.models.stock import Concept, Stock, StockConcept
from app.core.config import settings
from app.services.mock_data import RANKINGS, get_detail


def _mock_by_code() -> dict[str, dict]:
    return {item["code"]: item for item in RANKINGS}


def rankings_from_db(
    db: Session,
    trade_date: date,
    pool: str = "strong",
    min_score: float = 0,
    sector: str | None = None,
    concept: str | None = None,
    grade: str | None = None,
    keyword: str | None = None,
    exclude_st: bool = True,
    exclude_risk: bool = True,
    sort_by: str = "total_score",
) -> list[dict]:
    scores = db.query(StockScore).filter(StockScore.trade_date == trade_date).all()
    if not scores:
        return []

    mock_map = _mock_by_code()
    items: list[dict] = []
    for score in scores:
        stock = db.get(Stock, score.stock_code)
        if not stock:
            continue
        if exclude_st and stock.is_st:
            continue
        if exclude_risk and stock.is_delisting_risk:
            continue
        if score.total_score < min_score:
            continue
        if grade and score.grade != grade:
            continue
        if keyword:
            lowered = keyword.lower()
            if lowered not in stock.code.lower() and lowered not in stock.name.lower():
                continue

        quote = db.get(RealtimeQuote, score.stock_code)
        limit = (
            db.query(LimitUpPool)
            .filter(LimitUpPool.stock_code == score.stock_code, LimitUpPool.trade_date == trade_date)
            .first()
        )
        sector_names = [
            row.name
            for row in db.query(Sector)
            .join(StockSector, StockSector.sector_id == Sector.id)
            .filter(StockSector.stock_code == score.stock_code)
            .all()
        ]
        concept_names = [
            row.name
            for row in db.query(Concept)
            .join(StockConcept, StockConcept.concept_id == Concept.id)
            .filter(StockConcept.stock_code == score.stock_code)
            .all()
        ]
        if sector and sector not in sector_names:
            continue
        if concept and concept not in concept_names:
            continue
        if pool == "limit_up" and not limit:
            continue

        factors = {
            factor.factor_key: factor.value
            for factor in db.query(ScoreFactor).filter(ScoreFactor.score_id == score.id).all()
        }
        for key in ("auction", "theme", "limit_up", "volume_price", "sector", "capital"):
            factors.setdefault(key, 0)

        mock = mock_map.get(score.stock_code, {}) if settings.allow_mock_data else {}
        item = {
            "rank": 0,
            "code": score.stock_code,
            "name": stock.name,
            "total_score": score.total_score,
            "latest_price": quote.latest_price if quote and quote.latest_price is not None else mock.get("latest_price", 0),
            "pct_change": quote.pct_change if quote and quote.pct_change is not None else mock.get("pct_change", 0),
            "sector": sector_names[0] if sector_names else mock.get("sector", stock.board or ""),
            "concepts": concept_names or mock.get("concepts", []),
            "grade": score.grade,
            "factors": factors,
            "first_limit_time": limit.first_limit_time if limit else mock.get("first_limit_time"),
            "consecutive_limit_count": limit.consecutive_limit_count if limit else mock.get("consecutive_limit_count", 0),
            "break_limit_count": limit.break_limit_count if limit else mock.get("break_limit_count", 0),
            "volume_ratio": quote.volume_ratio if quote and quote.volume_ratio is not None else mock.get("volume_ratio"),
            "reason": score.summary or mock.get("reason", ""),
        }
        items.append(item)

    if sort_by in {"auction", "theme", "limit_up", "volume_price", "sector", "capital"}:
        items.sort(key=lambda row: row["factors"].get(sort_by, 0), reverse=True)
    else:
        items.sort(key=lambda row: row["total_score"], reverse=True)
    for index, item in enumerate(items, start=1):
        item["rank"] = index
    return items


def get_stock_detail_from_db(db: Session, code: str, trade_date: date) -> dict | None:
    items = rankings_from_db(db, trade_date, keyword=code, exclude_st=False, exclude_risk=False)
    item = next((row for row in items if row["code"].lower() == code.lower()), None)
    if not item:
        return None
    recent = [
        row.total_score
        for row in db.query(StockScore)
        .filter(StockScore.stock_code == item["code"])
        .order_by(StockScore.trade_date.asc())
        .all()
    ]
    fallback = (get_detail(item["code"]) or {}) if settings.allow_mock_data else {}
    return {
        **item,
        "recent_scores": recent[-10:] or fallback.get("recent_scores", [item["total_score"]]),
        "kline": fallback.get("kline", []),
    }
