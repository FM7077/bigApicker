from pydantic import BaseModel


class ScoreFactors(BaseModel):
    auction: float
    theme: float
    limit_up: float
    volume_price: float
    sector: float
    capital: float


class StockRankingItem(BaseModel):
    rank: int
    code: str
    name: str
    total_score: float
    latest_price: float
    pct_change: float
    sector: str
    concepts: list[str]
    grade: str
    factors: ScoreFactors
    first_limit_time: str | None = None
    consecutive_limit_count: int = 0
    break_limit_count: int = 0
    volume_ratio: float | None = None
    reason: str


class StockDetail(BaseModel):
    rank: int | None = None
    code: str
    name: str
    sector: str
    concepts: list[str]
    latest_price: float
    pct_change: float
    total_score: float
    grade: str
    factors: ScoreFactors
    first_limit_time: str | None = None
    consecutive_limit_count: int = 0
    break_limit_count: int = 0
    volume_ratio: float | None = None
    reason: str
    recent_scores: list[float]
    kline: list[dict]
