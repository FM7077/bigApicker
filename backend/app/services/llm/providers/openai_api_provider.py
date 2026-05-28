import httpx

from app.core.config import settings
from app.services.llm.providers.base import LLMProvider
from app.services.llm.schemas import LLMAnalysisPayload, LLMRequestContext


class OpenAIAPIProvider(LLMProvider):
    name = "openai_api"

    def status(self) -> dict:
        return {
            "provider": self.name,
            "authorized": bool(settings.openai_api_key),
            "profile": None,
            "token_path": None,
            "message": "API key configured" if settings.openai_api_key else "OPENAI_API_KEY is empty",
        }

    async def generate_analysis(self, context: LLMRequestContext) -> LLMAnalysisPayload:
        if not settings.openai_api_key:
            return LLMAnalysisPayload(
                summary="OpenAI API Key 未配置，返回本地占位分析。",
                bullish_points=["评分结果已可用于展示"],
                risk_points=["未调用真实模型", "仅为占位内容"],
                concept_chain=context.data.get("concepts", [])[:3],
                score_explanation="API Key provider skeleton is ready.",
                confidence=0.4,
            )

        # Keep fallback provider minimal for MVP. The OAuth path is preferred.
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post(
                f"{settings.openai_base_url.rstrip('/')}/responses",
                headers={"Authorization": f"Bearer {settings.openai_api_key}"},
                json={
                    "model": settings.openai_model,
                    "input": f"Summarize this stock score as JSON: {context.model_dump_json()}",
                },
            )
            response.raise_for_status()

        return LLMAnalysisPayload(
            summary="OpenAI fallback request completed. Structured parsing will be expanded in the production pass.",
            bullish_points=["API Key fallback is reachable"],
            risk_points=["Structured output parser is not finalized"],
            concept_chain=context.data.get("concepts", [])[:3],
            score_explanation="Raw model response was received.",
            confidence=0.5,
        )
