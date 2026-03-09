from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.core.middlewares.auth import require_jwt
from app.models.schemas import NLPRequest, NLPResponse
from app.services.nlp_service import NLPService

router = APIRouter(prefix="/data", tags=["Data - NLP"])


@router.post(
    "/nlp",
    response_model=NLPResponse,
    summary="Query data using natural language (Text-to-SQL)",
)
async def nlp_query(
    body: NLPRequest,
    payload: dict = Depends(require_jwt),
    session: AsyncSession = Depends(get_session),
) -> NLPResponse:
    svc = NLPService(session)
    result = await svc.query(body.query)
    return NLPResponse(**result)
