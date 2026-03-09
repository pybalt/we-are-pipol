from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from strawberry.fastapi import GraphQLRouter

from app.core.database import get_session
from app.core.middlewares.auth import require_scope
from app.graphql.schema import schema


async def get_graphql_context(
    payload: dict = Depends(require_scope("data:read")),
    session: AsyncSession = Depends(get_session),
) -> dict:
    return {"session": session, "user": payload}


router = APIRouter(prefix="/data", tags=["Data - GraphQL"])
graphql_app = GraphQLRouter(
    schema,
    path="/graphql",
    context_getter=get_graphql_context,
)
router.include_router(graphql_app)
