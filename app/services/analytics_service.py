from sqlalchemy.ext.asyncio import AsyncSession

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
        return await get_distinct_brands(self.session)

    async def list_categories(self) -> list[str]:
        return await get_distinct_categories(self.session)

    async def get_aggregated(
        self,
        group_by: str,
        date_from: int | None = None,
        date_to: int | None = None,
        brand: str | None = None,
    ) -> list[dict]:
        return await get_aggregated(
            self.session,
            group_by=group_by,
            date_from=date_from,
            date_to=date_to,
            brand=brand,
        )
