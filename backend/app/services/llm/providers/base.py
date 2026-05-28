from abc import ABC, abstractmethod

from app.services.llm.schemas import LLMAnalysisPayload, LLMRequestContext


class LLMProvider(ABC):
    name: str

    @abstractmethod
    def status(self) -> dict:
        raise NotImplementedError

    @abstractmethod
    async def generate_analysis(self, context: LLMRequestContext) -> LLMAnalysisPayload:
        raise NotImplementedError
