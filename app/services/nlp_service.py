import hashlib
import re
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.cache.cache_manager import cache_get, cache_set

def _sql_cache_key(normalized_sql: str) -> str:
    canonical = re.sub(r"\s+", " ", normalized_sql.strip()).lower()
    h = hashlib.sha256(canonical.encode()).hexdigest()[:16]
    return f"nlp_sql:{h}"
from app.core.config import settings
from app.core.providers.gemini_provider import GeminiProvider

NLP_CACHE_TTL = 300

SCHEMA_DESC = """
CREATE TABLE product_events (
  id INTEGER PRIMARY KEY,
  date INTEGER,
  client_id INTEGER,
  ga_view_id BIGINT,
  device_type_id BIGINT,
  source_medium_id BIGINT,
  sku TEXT,
  category_ga TEXT,
  cart_additions INTEGER,
  product_revenue REAL,
  cart_removals INTEGER,
  product_detail_views INTEGER,
  product_quantity INTEGER,
  product_name_ga TEXT,
  page_views INTEGER,
  flag_pipol INTEGER,
  sasasa TEXT,
  ga_product_id BIGINT,
  product_name TEXT,
  sku_1 TEXT,
  brand TEXT,
  product_code TEXT,
  category_full TEXT,
  category_main TEXT
);
"""


_FORBIDDEN_SQL = re.compile(
    r"\b(DELETE|INSERT|UPDATE|DROP|ALTER|CREATE|TRUNCATE|REPLACE|"
    r"EXEC(UTE)?|RETURNING|VACUUM|ATTACH|DETACH)\b",
    re.IGNORECASE,
)
_FORBIDDEN_FUNCTIONS = re.compile(
    r"\b(run_sql|exec_sql|execute_sql|load_extension|eval)\s*\(",
    re.IGNORECASE,
)


def _normalize_sql(sql: str) -> str:
    out = sql.strip().strip("`").strip()
    for prefix in ("sqlite", "sql"):
        if out.lower().startswith(prefix):
            out = out[len(prefix) :].lstrip()
            break
    return out.rstrip(";").strip()


def _is_select_only(sql: str) -> bool:
    cleaned = re.sub(r"\s+", " ", sql.strip()).rstrip(";").strip()
    no_comments = cleaned.split("--")[0].strip()
    if ";" in no_comments:
        return False
    upper = no_comments.upper()
    if not upper.startswith("SELECT"):
        return False
    if _FORBIDDEN_SQL.search(no_comments):
        return False
    if _FORBIDDEN_FUNCTIONS.search(no_comments):
        return False
    return True


async def get_sample_rows(session: AsyncSession) -> str:
    result = await session.execute(
        text("SELECT * FROM product_events LIMIT 3")
    )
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
            return {
                "answer": "Please provide a question.",
                "sql_query": None,
                "raw_data": [],
            }
        if not settings.gemini_api_key:
            return {
                "answer": "NLP service unavailable: GEMINI_API_KEY not configured.",
                "sql_query": None,
                "raw_data": [],
            }
        sample = await get_sample_rows(self.session)
        raw_sql = await self.llm.generate_sql(SCHEMA_DESC, question.strip(), sample)
        sql = _normalize_sql(raw_sql)
        if not _is_select_only(sql):
            return {
                "answer": "Generated query is not a valid read-only SELECT. Refused execution.",
                "sql_query": raw_sql,
                "raw_data": [],
            }
        key = _sql_cache_key(sql)
        data = await cache_get(key)
        if data is None:
            try:
                data = await execute_readonly_sql(self.session, sql)
            except Exception as e:
                return {
                    "answer": f"Query execution failed: {str(e)}",
                    "sql_query": raw_sql,
                    "raw_data": [],
                }
            await cache_set(key, data, ttl_seconds=NLP_CACHE_TTL)
        answer = await self.llm.format_response(question, data)
        return {"answer": answer, "sql_query": raw_sql, "raw_data": data}
