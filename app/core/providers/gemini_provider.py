import asyncio
import google.generativeai as genai

from app.core.config import settings
from app.core.interfaces.llm_provider import ILLMProvider


class GeminiProvider(ILLMProvider):
    MODEL = "gemini-2.5-flash"
    def __init__(self) -> None:
        genai.configure(api_key=settings.gemini_api_key)

    async def generate_sql(self, schema: str, question: str, sample_rows: str) -> str:
        prompt = f"""You are a SQL expert. Given this SQLite schema and sample data, generate ONLY a valid SQLite SELECT query.
Return nothing but the SQL query, no explanation.

Schema:
{schema}

Sample rows (first 3):
{sample_rows}

Question: {question}

Rules: Use table name product_events. Return only SELECT statements. No INSERT/UPDATE/DELETE."""
        model = genai.GenerativeModel(self.MODEL)

        def _generate() -> str:
            response = model.generate_content(prompt)
            return response.text.strip().strip("`").strip()

        return await asyncio.to_thread(_generate)

    async def format_response(self, question: str, data: list[dict]) -> str:
        if not data:
            return "No data found for your query."
        prompt = f"""The user asked: "{question}"
Here is the query result (as JSON): {data[:10]}

Provide a brief, natural language answer in the same language as the question."""
        model = genai.GenerativeModel(self.MODEL)

        def _generate() -> str:
            response = model.generate_content(prompt)
            return response.text.strip()

        return await asyncio.to_thread(_generate)
