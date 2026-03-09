from sqlalchemy.ext.asyncio import AsyncSession

from app.core.cache.cache_manager import cache_get, cache_key, cache_set
from app.models.product_event import ProductEvent
from app.repositories.product_event_repository import (
    get_aggregated,
    get_distinct_brands,
    get_distinct_categories,
    get_event_by_id,
    get_events,
)


class AnalyticsService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def list_events(
        self,
        limit: int = 50,
        offset: int = 0,
        date_from: int | None = None,
        date_to: int | None = None,
        brand: str | None = None,
        sku: str | None = None,
        category_main: str | None = None,
    ) -> list[ProductEvent]:
        return await get_events(
            self.session,
            limit=limit,
            offset=offset,
            date_from=date_from,
            date_to=date_to,
            brand=brand,
            sku=sku,
            category_main=category_main,
        )

    async def get_event(self, event_id: int) -> ProductEvent | None:
        return await get_event_by_id(self.session, event_id)

    async def list_brands(self) -> list[str]:
        key = cache_key("analytics", "brands")
        cached = await cache_get(key)
        if cached is not None:
            return cached
        out = await get_distinct_brands(self.session)
        await cache_set(key, out, ttl_seconds=600)
        return out

    async def list_categories(self) -> list[str]:
        key = cache_key("analytics", "categories")
        cached = await cache_get(key)
        if cached is not None:
            return cached
        out = await get_distinct_categories(self.session)
        await cache_set(key, out, ttl_seconds=600)
        return out

    async def get_aggregated(
        self,
        group_by: str,
        date_from: int | None = None,
        date_to: int | None = None,
        brand: str | None = None,
    ) -> list[dict]:
        key = cache_key("analytics", "agg", group_by, date_from, date_to, brand)
        cached = await cache_get(key)
        if cached is not None:
            return cached
        out = await get_aggregated(
            self.session,
            group_by=group_by,
            date_from=date_from,
            date_to=date_to,
            brand=brand,
        )
        await cache_set(key, out, ttl_seconds=300)
        return out
