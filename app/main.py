from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.cache.redis_client import close_redis
from app.core.database import async_session_factory, init_db
from app.core.csv_loader import ensure_data_loaded
from app.endpoints.auth_router import router as auth_router
from app.endpoints.graphql_router import router as graphql_router
from app.endpoints.nlp_router import router as nlp_router
from app.models.product_event import ProductEvent
from app.models.schemas import HealthResponse


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    async with async_session_factory() as session:
        await ensure_data_loaded(session)
    yield
    await close_redis()


app = FastAPI(title="We Are Pipol API", lifespan=lifespan)

app.include_router(auth_router)
app.include_router(graphql_router)
app.include_router(nlp_router)


@app.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    return HealthResponse(status="ok")
