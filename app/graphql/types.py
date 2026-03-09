import strawberry

from app.models.product_event import ProductEvent


@strawberry.type
class ProductEventType:
    id: int
    date: int
    client_id: int
    sku: str | None
    product_name: str | None
    brand: str | None
    category_main: str | None
    cart_additions: int
    product_revenue: float
    product_detail_views: int
    product_quantity: int
    page_views: int

    @classmethod
    def from_orm(cls, event: ProductEvent) -> "ProductEventType":
        return cls(
            id=event.id,
            date=event.date,
            client_id=event.client_id,
            sku=event.sku,
            product_name=event.product_name,
            brand=event.brand,
            category_main=event.category_main,
            cart_additions=event.cart_additions,
            product_revenue=event.product_revenue,
            product_detail_views=event.product_detail_views,
            product_quantity=event.product_quantity,
            page_views=event.page_views,
        )


@strawberry.input
class ProductEventFilter:
    date_from: int | None = None
    date_to: int | None = None
    brand: str | None = None
    sku: str | None = None
    category_main: str | None = None


@strawberry.type
class AggregatedMetricsType:
    key: str
    cart_additions: float
    product_revenue: float
    product_detail_views: float
