from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.product_event import ProductEvent


async def get_events(
    session: AsyncSession,
    limit: int = 50,
    offset: int = 0,
    date_from: int | None = None,
    date_to: int | None = None,
    brand: str | None = None,
    sku: str | None = None,
    category_main: str | None = None,
) -> list[ProductEvent]:
    q = select(ProductEvent)
    if date_from is not None:
        q = q.where(ProductEvent.date >= date_from)
    if date_to is not None:
        q = q.where(ProductEvent.date <= date_to)
    if brand:
        q = q.where(ProductEvent.brand == brand)
    if sku:
        q = q.where(ProductEvent.sku == sku)
    if category_main:
        q = q.where(ProductEvent.category_main == category_main)
    q = q.order_by(ProductEvent.id).limit(limit).offset(offset)
    result = await session.execute(q)
    return list(result.scalars().all())


async def get_event_by_id(session: AsyncSession, event_id: int) -> ProductEvent | None:
    result = await session.execute(select(ProductEvent).where(ProductEvent.id == event_id))
    return result.scalar_one_or_none()


async def get_distinct_brands(session: AsyncSession) -> list[str]:
    result = await session.execute(
        select(ProductEvent.brand).where(ProductEvent.brand.isnot(None)).distinct()
    )
    return [r for r in result.scalars().all() if r]


async def get_distinct_categories(session: AsyncSession) -> list[str]:
    result = await session.execute(
        select(ProductEvent.category_main)
        .where(ProductEvent.category_main.isnot(None))
        .distinct()
    )
    return [r for r in result.scalars().all() if r]


async def get_aggregated(
    session: AsyncSession,
    group_by: str,
    date_from: int | None = None,
    date_to: int | None = None,
    brand: str | None = None,
) -> list[dict]:
    col = getattr(ProductEvent, group_by, None)
    if col is None or group_by not in ("brand", "category_main", "sku", "date"):
        return []
    q = (
        select(
            col,
            func.sum(ProductEvent.cart_additions).label("cart_additions"),
            func.sum(ProductEvent.product_revenue).label("product_revenue"),
            func.sum(ProductEvent.product_detail_views).label("product_detail_views"),
        )
        .where(col.isnot(None))
        .group_by(col)
    )
    if date_from is not None:
        q = q.where(ProductEvent.date >= date_from)
    if date_to is not None:
        q = q.where(ProductEvent.date <= date_to)
    if brand and group_by != "brand":
        q = q.where(ProductEvent.brand == brand)
    result = await session.execute(q)
    return [dict(r._mapping) for r in result.all()]
