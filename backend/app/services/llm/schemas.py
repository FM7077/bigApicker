from pydantic import BaseModel, Field


class LLMAnalysisPayload(BaseModel):
    summary: str
    bullish_points: list[str] = Field(default_factory=list)
    risk_points: list[str] = Field(default_factory=list)
    concept_chain: list[str] = Field(default_factory=list)
    score_explanation: str
    confidence: float = Field(ge=0, le=1, default=0.5)
    disclaimer: str = "仅为量化辅助分析，不构成投资建议"


class LLMRequestContext(BaseModel):
    trade_date: str
    analysis_type: str
    data: dict
