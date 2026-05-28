from dataclasses import dataclass

from app.services.scoring.config import FACTOR_WEIGHTS


@dataclass(frozen=True)
class ScoreInput:
    pct_change: float = 0
    volume_ratio: float = 1
    is_limit_up: bool = False
    consecutive_limit_count: int = 0
    break_limit_count: int = 0
    sector_heat: float = 50
    concept_count: int = 0
    capital_signal: float = 50
    is_risk: bool = False


@dataclass(frozen=True)
class ScoreOutput:
    total_score: float
    grade: str
    factors: dict[str, float]
    risk_penalty: float


def clamp(value: float, low: float = 0, high: float = 100) -> float:
    return max(low, min(high, value))


def grade_for(score: float, is_risk: bool = False) -> str:
    if is_risk:
        return "Risk"
    if score >= 85:
        return "S"
    if score >= 75:
        return "A"
    if score >= 65:
        return "B"
    if score >= 55:
        return "C"
    return "Watch"


def score_stock(data: ScoreInput) -> ScoreOutput:
    auction = clamp(55 + data.pct_change * 2.2 + (data.volume_ratio - 1) * 12)
    theme = clamp(50 + data.concept_count * 9 + data.sector_heat * 0.25)
    limit_up = clamp(55 + (28 if data.is_limit_up else 0) + data.consecutive_limit_count * 6 - data.break_limit_count * 8)
    volume_price = clamp(55 + data.pct_change * 1.4 + (data.volume_ratio - 1) * 18)
    sector = clamp(data.sector_heat)
    capital = clamp(data.capital_signal + (data.volume_ratio - 1) * 8)
    risk_penalty = 18 if data.is_risk else 0

    factors = {
        "auction": round(auction, 1),
        "theme": round(theme, 1),
        "limit_up": round(limit_up, 1),
        "volume_price": round(volume_price, 1),
        "sector": round(sector, 1),
        "capital": round(capital, 1),
    }
    weighted = sum(factors[key] * weight for key, weight in FACTOR_WEIGHTS.items())
    total = round(clamp(weighted - risk_penalty), 1)
    return ScoreOutput(total_score=total, grade=grade_for(total, data.is_risk), factors=factors, risk_penalty=risk_penalty)
