from datetime import date as date_type, datetime

from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.models.analysis import LLMAnalysis
from app.models.market_data import DailyQuote, LimitUpPool, RealtimeQuote, Sector, StockSector
from app.models.score import ScoreFactor, StockScore
from app.models.stock import Concept, Stock, StockConcept
from app.schemas.ingest import HermesRankingIngestRequest, HermesRankingIngestResponse
from app.services.data_provider.normalizer import normalize_code
from app.services.scoring.config import FACTOR_LABELS

router = APIRouter()


@router.post("/hermes/rankings", response_model=HermesRankingIngestResponse)
def ingest_hermes_rankings(
    payload: HermesRankingIngestRequest,
    x_hermes_token: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> dict:
    _verify_token(x_hermes_token)
    trade_date = date_type.fromisoformat(payload.trade_date)

    if payload.replace:
        _clear_trade_date(db, trade_date)

    saved_scores = 0
    saved_analyses = 0
    for item in payload.items:
        code = normalize_code(item.code)
        stock = db.get(Stock, code) or Stock(code=code, name=item.name, exchange=code.split(".")[-1])
        stock.name = item.name
        stock.exchange = code.split(".")[-1] if "." in code else stock.exchange
        stock.board = item.sector or stock.board
        stock.is_active = True
        db.add(stock)
        db.flush()

        quote = db.get(RealtimeQuote, code) or RealtimeQuote(stock_code=code)
        quote.latest_price = item.latest_price
        quote.pct_change = item.pct_change
        quote.volume_ratio = item.volume_ratio
        quote.turnover_rate = item.turnover_rate
        quote.amount = item.amount
        quote.updated_at = datetime.utcnow()
        db.add(quote)

        db.add(
            DailyQuote(
                stock_code=code,
                trade_date=trade_date,
                close=item.latest_price,
                pct_change=item.pct_change,
                amount=item.amount,
            )
        )

        if item.first_limit_time or item.pct_change >= 9.8:
            db.add(
                LimitUpPool(
                    stock_code=code,
                    trade_date=trade_date,
                    first_limit_time=item.first_limit_time,
                    last_limit_time=item.last_limit_time,
                    consecutive_limit_count=item.consecutive_limit_count or 1,
                    break_limit_count=item.break_limit_count,
                    sealed_amount=item.sealed_amount,
                )
            )

        _replace_sector_links(db, code, item.sector)
        _replace_concept_links(db, code, item.concepts)

        score = StockScore(
            stock_code=code,
            trade_date=trade_date,
            total_score=item.total_score,
            grade=item.grade,
            summary=item.reason,
        )
        db.add(score)
        db.flush()
        for key, value in item.factors.model_dump().items():
            db.add(
                ScoreFactor(
                    score_id=score.id,
                    factor_key=key,
                    factor_name=FACTOR_LABELS.get(key, key),
                    value=value,
                    explanation=f"Hermes provided {key} score",
                )
            )
        saved_scores += 1

        if item.analysis:
            db.add(
                LLMAnalysis(
                    stock_code=code,
                    trade_date=trade_date,
                    analysis_type="stock",
                    model_name=payload.source,
                    result_json=item.analysis.model_dump(),
                    prompt_snapshot=f"provided by {payload.source}",
                )
            )
            saved_analyses += 1

    db.commit()
    return {
        "trade_date": trade_date.isoformat(),
        "source": payload.source,
        "received": len(payload.items),
        "saved_scores": saved_scores,
        "saved_analyses": saved_analyses,
        "replace": payload.replace,
    }


def _verify_token(token: str | None) -> None:
    if settings.hermes_ingest_token and token != settings.hermes_ingest_token:
        raise HTTPException(status_code=401, detail="Invalid Hermes ingest token")


def _clear_trade_date(db: Session, trade_date: date_type) -> None:
    score_ids = select(StockScore.id).where(StockScore.trade_date == trade_date)
    existing_codes = [row[0] for row in db.query(StockScore.stock_code).filter(StockScore.trade_date == trade_date).all()]
    db.execute(delete(ScoreFactor).where(ScoreFactor.score_id.in_(score_ids)))
    db.execute(delete(StockScore).where(StockScore.trade_date == trade_date))
    db.execute(delete(DailyQuote).where(DailyQuote.trade_date == trade_date))
    db.execute(delete(LimitUpPool).where(LimitUpPool.trade_date == trade_date))
    db.execute(delete(LLMAnalysis).where(LLMAnalysis.trade_date == trade_date))
    if existing_codes:
        db.execute(delete(RealtimeQuote).where(RealtimeQuote.stock_code.in_(existing_codes)))


def _replace_sector_links(db: Session, stock_code: str, sector_name: str) -> None:
    db.execute(delete(StockSector).where(StockSector.stock_code == stock_code))
    if not sector_name:
        return
    sector = db.query(Sector).filter(Sector.name == sector_name).one_or_none() or Sector(name=sector_name)
    sector.heat_score = sector.heat_score or 0
    db.add(sector)
    db.flush()
    db.merge(StockSector(stock_code=stock_code, sector_id=sector.id))


def _replace_concept_links(db: Session, stock_code: str, concept_names: list[str]) -> None:
    db.execute(delete(StockConcept).where(StockConcept.stock_code == stock_code))
    for name in concept_names:
        concept_name = name.strip()
        if not concept_name:
            continue
        concept = db.query(Concept).filter(Concept.name == concept_name).one_or_none() or Concept(name=concept_name)
        db.add(concept)
        db.flush()
        db.merge(StockConcept(stock_code=stock_code, concept_id=concept.id))
