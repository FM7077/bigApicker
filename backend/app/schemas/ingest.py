from pydantic import BaseModel, Field


class HermesScoreFactors(BaseModel):
    auction: float = 0
    theme: float = 0
    limit_up: float = 0
    volume_price: float = 0
    sector: float = 0
    capital: float = 0


class HermesAnalysisPayload(BaseModel):
    summary: str
    bullish_points: list[str] = Field(default_factory=list)
    risk_points: list[str] = Field(default_factory=list)
    concept_chain: list[str] = Field(default_factory=list)
    score_explanation: str = ""
    confidence: float = Field(default=0.5, ge=0, le=1)
    disclaimer: str = "仅为量化辅助分析，不构成投资建议"


class HermesCandidate(BaseModel):
    code: str
    name: str
    total_score: float = Field(ge=0, le=100)
    grade: str = "B"
    latest_price: float = 0
    pct_change: float = 0
    sector: str = ""
    concepts: list[str] = Field(default_factory=list)
    factors: HermesScoreFactors = Field(default_factory=HermesScoreFactors)
    first_limit_time: str | None = None
    last_limit_time: str | None = None
    consecutive_limit_count: int = 0
    break_limit_count: int = 0
    sealed_amount: float | None = None
    volume_ratio: float | None = None
    turnover_rate: float | None = None
    amount: float | None = None
    reason: str = ""
    analysis: HermesAnalysisPayload | None = None


class HermesRankingIngestRequest(BaseModel):
    trade_date: str
    source: str = "hermes"
    replace: bool = True
    items: list[HermesCandidate]


class HermesRankingIngestResponse(BaseModel):
    trade_date: str
    source: str
    received: int
    saved_scores: int
    saved_analyses: int
    replace: bool
