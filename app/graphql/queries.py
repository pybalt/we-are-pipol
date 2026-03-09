import strawberry
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.graphql.types import AggregatedMetricsType, ProductEventFilter, ProductEventType
from app.services.analytics_service import AnalyticsService


@strawberry.type
class Query:
    @strawberry.field
    async def product_events(
        self,
        info: strawberry.Info,
        limit: int = 50,
        offset: int = 0,
        filters: ProductEventFilter | None = None,
    ) -> list[ProductEventType]:
        session: AsyncSession = info.context["session"]
        svc = AnalyticsService(session)
        f = filters or ProductEventFilter()
        events = await svc.list_events(
            limit=limit,
            offset=offset,
            date_from=f.date_from,
            date_to=f.date_to,
            brand=f.brand,
            sku=f.sku,
            category_main=f.category_main,
        )
        return [ProductEventType.from_orm(e) for e in events]

    @strawberry.field
    async def product_event(
        self,
        info: strawberry.Info,
        id: int,
    ) -> ProductEventType | None:
        session: AsyncSession = info.context["session"]
        svc = AnalyticsService(session)
        event = await svc.get_event(id)
        return ProductEventType.from_orm(event) if event else None

    @strawberry.field
    async def brands(self, info: strawberry.Info) -> list[str]:
        session: AsyncSession = info.context["session"]
        svc = AnalyticsService(session)
        return await svc.list_brands()

    @strawberry.field
    async def categories(self, info: strawberry.Info) -> list[str]:
        session: AsyncSession = info.context["session"]
        svc = AnalyticsService(session)
        return await svc.list_categories()

    @strawberry.field
    async def aggregated_metrics(
        self,
        info: strawberry.Info,
        group_by: str,
        filters: ProductEventFilter | None = None,
    ) -> list[AggregatedMetricsType]:
        session: AsyncSession = info.context["session"]
        svc = AnalyticsService(session)
        f = filters or ProductEventFilter()
        rows = await svc.get_aggregated(
            group_by=group_by,
            date_from=f.date_from,
            date_to=f.date_to,
            brand=f.brand,
        )
        return [
            AggregatedMetricsType(
                key=str(r.get(group_by, "")),
                cart_additions=float(r.get("cart_additions", 0)),
                product_revenue=float(r.get("product_revenue", 0)),
                product_detail_views=float(r.get("product_detail_views", 0)),
            )
            for r in rows
        ]
