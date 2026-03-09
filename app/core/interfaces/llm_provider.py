from abc import ABC, abstractmethod


class ILLMProvider(ABC):
    @abstractmethod
    async def generate_sql(self, schema: str, question: str, sample_rows: str) -> str:
        pass

    @abstractmethod
    async def format_response(self, question: str, data: list[dict]) -> str:
        pass
