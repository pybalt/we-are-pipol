from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.cache.cache_manager import cache_get, cache_set
from app.core.config import settings
from app.core.providers.gemini_provider import GeminiProvider
from app.services.nlp.utils import SCHEMA_DESC, is_select_only, normalize_sql, sql_cache_key

NLP_CACHE_TTL = 300


async def get_sample_rows(session: AsyncSession) -> str:
    result = await session.execute(text("SELECT * FROM product_events LIMIT 3"))
    rows = result.fetchall()
    return str([dict(r._mapping) for r in rows])


async def execute_readonly_sql(session: AsyncSession, sql: str) -> list[dict]:
    result = await session.execute(text(sql))
    rows = result.fetchall()
    return [dict(r._mapping) for r in rows]


class NLPService:
    def __init__(self, session: AsyncSession, llm: GeminiProvider | None = None):
        self.session = session
        self.llm = llm or GeminiProvider()

    async def query(self, question: str) -> dict:
        if not question or not question.strip():
            return {"answer": "Please provide a question.", "sql_query": None, "raw_data": []}
        if not settings.gemini_api_key:
            return {
                "answer": "NLP service unavailable: GEMINI_API_KEY not configured.",
                "sql_query": None,
                "raw_data": [],
            }
        sample = await get_sample_rows(self.session)
        raw_sql = await self.llm.generate_sql(SCHEMA_DESC, question.strip(), sample)
        sql = normalize_sql(raw_sql)
        if not is_select_only(sql):
            return {
                "answer": "Generated query is not a valid read-only SELECT. Refused execution.",
                "sql_query": raw_sql,
                "raw_data": [],
            }
        key = sql_cache_key(sql)
        data = await cache_get(key)
        if data is None:
            try:
                data = await execute_readonly_sql(self.session, sql)
            except Exception as e:
                return {"answer": f"Query execution failed: {str(e)}", "sql_query": raw_sql, "raw_data": []}
            await cache_set(key, data, ttl_seconds=NLP_CACHE_TTL)
        answer = await self.llm.format_response(question, data)
        return {"answer": answer, "sql_query": raw_sql, "raw_data": data}
