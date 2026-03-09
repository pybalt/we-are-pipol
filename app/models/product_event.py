from sqlalchemy import BigInteger, Integer, String, Text, Float
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class ProductEvent(Base):
    __tablename__ = "product_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    date: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    client_id: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    ga_view_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    device_type_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    source_medium_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    sku: Mapped[str] = mapped_column(String(64), nullable=True, index=True)
    category_ga: Mapped[str] = mapped_column(String(512), nullable=True)
    cart_additions: Mapped[int] = mapped_column(Integer, default=0)
    product_revenue: Mapped[float] = mapped_column(Float, default=0.0)
    cart_removals: Mapped[int] = mapped_column(Integer, nullable=True)
    product_detail_views: Mapped[int] = mapped_column(Integer, default=0)
    product_quantity: Mapped[int] = mapped_column(Integer, default=0)
    product_name_ga: Mapped[str] = mapped_column(String(512), nullable=True)
    page_views: Mapped[int] = mapped_column(Integer, default=0)
    flag_pipol: Mapped[int] = mapped_column(Integer, default=0)
    sasasa: Mapped[str] = mapped_column(String(32), nullable=True)
    ga_product_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    product_name: Mapped[str] = mapped_column(String(512), nullable=True, index=True)
    sku_1: Mapped[str] = mapped_column(String(64), nullable=True)
    brand: Mapped[str] = mapped_column(String(128), nullable=True, index=True)
    product_code: Mapped[str] = mapped_column(String(64), nullable=True)
    category_full: Mapped[str] = mapped_column(Text, nullable=True)
    category_main: Mapped[str] = mapped_column(String(256), nullable=True, index=True)
