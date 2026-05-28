from pydantic import BaseModel, Field


class AnalysisResult(BaseModel):
    summary: str
    bullish_points: list[str]
    risk_points: list[str]
    concept_chain: list[str]
    score_explanation: str
    confidence: float = Field(ge=0, le=1)
    disclaimer: str


class LLMStatus(BaseModel):
    provider: str
    authorized: bool
    profile: str | None = None
    token_path: str | None = None
    cli_path: str | None = None
    token_detected: bool | None = None
    message: str
