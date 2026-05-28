from datetime import date

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.market_data import LimitUpPool, RealtimeQuote, Sector, StockSector
from app.models.score import ScoreFactor, StockScore
from app.models.stock import Concept, Stock, StockConcept
from app.services.mock_data import RANKINGS
from app.services.enhancements import load_scoring_weights
from app.services.scoring.config import FACTOR_LABELS
from app.services.scoring.engine import ScoreInput, ScoreOutput, score_stock


def calculate_for_candidate(candidate: dict, sector_heat: float = 70) -> ScoreOutput:
    pct_change = float(candidate.get("pct_change") or 0)
    volume_ratio = float(candidate.get("volume_ratio") or 1)
    return score_stock(
        ScoreInput(
            pct_change=pct_change,
            volume_ratio=volume_ratio,
            is_limit_up=bool(candidate.get("first_limit_time")) or pct_change >= 9.8,
            consecutive_limit_count=int(candidate.get("consecutive_limit_count") or 0),
            break_limit_count=int(candidate.get("break_limit_count") or 0),
            sector_heat=sector_heat,
            concept_count=len(candidate.get("concepts") or []),
            capital_signal=72 if volume_ratio >= 1 else 55,
            is_risk=False,
        )
    )


def weighted_total(factors: dict[str, float], is_risk: bool = False) -> tuple[float, str]:
    from app.services.scoring.engine import clamp, grade_for

    weights = load_scoring_weights()
    total_weight = sum(weights.values()) or 1
    weighted = sum(factors.get(key, 0) * weight for key, weight in weights.items()) / total_weight
    penalty = 18 if is_risk else 0
    total = round(clamp(weighted - penalty), 1)
    return total, grade_for(total, is_risk)


def calculate_and_store_scores(db: Session, trade_date: date) -> int:
    db.execute(delete(ScoreFactor).where(ScoreFactor.score_id.in_(select(StockScore.id).where(StockScore.trade_date == trade_date))))
    db.execute(delete(StockScore).where(StockScore.trade_date == trade_date))

    candidates = RANKINGS if settings.allow_mock_data else _db_candidates(db, trade_date)
    count = 0
    for candidate in candidates:
        output = calculate_for_candidate(candidate, sector_heat=78)
        total_score, grade = weighted_total(output.factors)
        score = StockScore(
            stock_code=candidate["code"],
            trade_date=trade_date,
            total_score=total_score,
            grade=grade,
            summary=candidate["reason"],
        )
        db.add(score)
        db.flush()
        for key, value in output.factors.items():
            db.add(
                ScoreFactor(
                    score_id=score.id,
                    factor_name=FACTOR_LABELS[key],
                    factor_key=key,
                    value=value,
                    explanation=f"{FACTOR_LABELS[key]} 规则评分",
                )
            )
        count += 1
    db.commit()
    return count


def _db_candidates(db: Session, trade_date: date) -> list[dict]:
    candidates: list[dict] = []
    limits = {
        row.stock_code: row
        for row in db.query(LimitUpPool).filter(LimitUpPool.trade_date == trade_date).all()
    }
    for quote in db.query(RealtimeQuote).all():
        stock = db.get(Stock, quote.stock_code)
        if not stock:
            continue
        sector_names = [
            row.name
            for row in db.query(Sector)
            .join(StockSector, StockSector.sector_id == Sector.id)
            .filter(StockSector.stock_code == quote.stock_code)
            .all()
        ]
        concept_names = [
            row.name
            for row in db.query(Concept)
            .join(StockConcept, StockConcept.concept_id == Concept.id)
            .filter(StockConcept.stock_code == quote.stock_code)
            .all()
        ]
        limit = limits.get(quote.stock_code)
        pct_change = quote.pct_change or 0
        if pct_change < 0 and not limit:
            continue
        candidates.append(
            {
                "code": quote.stock_code,
                "name": stock.name,
                "latest_price": quote.latest_price or 0,
                "pct_change": pct_change,
                "sector": sector_names[0] if sector_names else stock.board or "",
                "concepts": concept_names,
                "first_limit_time": limit.first_limit_time if limit else None,
                "consecutive_limit_count": limit.consecutive_limit_count if limit else 0,
                "break_limit_count": limit.break_limit_count if limit else 0,
                "volume_ratio": quote.volume_ratio or 1,
                "reason": "基于实时行情与涨停池自动评分",
            }
        )
    return candidates
