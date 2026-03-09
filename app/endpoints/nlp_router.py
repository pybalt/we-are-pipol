from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.core.middlewares.auth import require_jwt
from app.services.nlp_service import NLPService

router = APIRouter(prefix="/data", tags=["Data - NLP"])


class NLPRequest(BaseModel):
    query: str

    model_config = {"json_schema_extra": {"examples": [{"query": "What are the top 5 brands by revenue?"}]}}


class NLPResponse(BaseModel):
    answer: str
    sql_query: str | None
    raw_data: list[dict]

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "answer": "The top 5 brands by revenue are AA, 3M, CASABLANCA...",
                    "sql_query": "SELECT brand, SUM(product_revenue) as total FROM product_events GROUP BY brand ORDER BY total DESC LIMIT 5",
                    "raw_data": [{"brand": "AA", "total": 250025.19}],
                }
            ]
        }
    }


@router.post("/nlp", response_model=NLPResponse)
async def nlp_query(
    body: NLPRequest,
    payload: dict = Depends(require_jwt),
    session: AsyncSession = Depends(get_session),
) -> NLPResponse:
    svc = NLPService(session)
    result = await svc.query(body.query)
    return NLPResponse(**result)
