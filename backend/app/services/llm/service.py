from app.core.config import settings
from app.services.llm.providers.base import LLMProvider
from app.services.llm.providers.codex_oauth_provider import CodexOAuthProvider
from app.services.llm.providers.openai_api_provider import OpenAIAPIProvider
from app.services.llm.schemas import LLMAnalysisPayload, LLMRequestContext


class LLMService:
    def __init__(self, provider: LLMProvider | None = None) -> None:
        self.provider = provider or self._build_provider()

    def _build_provider(self) -> LLMProvider:
        if settings.llm_provider == "openai_api":
            return OpenAIAPIProvider()
        return CodexOAuthProvider()

    def status(self) -> dict:
        return self.provider.status()

    async def generate_stock_analysis(self, stock: dict, trade_date: str) -> LLMAnalysisPayload:
        return await self.provider.generate_analysis(
            LLMRequestContext(trade_date=trade_date, analysis_type="stock", data=stock)
        )

    async def explain_score(self, stock: dict, trade_date: str) -> LLMAnalysisPayload:
        return await self.provider.generate_analysis(
            LLMRequestContext(trade_date=trade_date, analysis_type="score", data=stock)
        )

    async def generate_sector_review(self, sector: dict, trade_date: str) -> LLMAnalysisPayload:
        return await self.provider.generate_analysis(
            LLMRequestContext(trade_date=trade_date, analysis_type="sector", data=sector)
        )

    async def generate_daily_review(self, payload: dict, trade_date: str) -> LLMAnalysisPayload:
        return await self.provider.generate_analysis(
            LLMRequestContext(trade_date=trade_date, analysis_type="daily", data=payload)
        )
