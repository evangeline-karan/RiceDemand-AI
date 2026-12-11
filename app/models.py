from sqlalchemy import String, Integer, Float, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )

    sku: Mapped[str] = mapped_column(
        String(30), unique=True, nullable=False
    )

    name: Mapped[str] = mapped_column(
        String(100), nullable=False
    )

    category: Mapped[str] = mapped_column(
        String(50), nullable=False
    )

    unit_price: Mapped[float] = mapped_column(
        Float, nullable=False
    )

    stock_quantity: Mapped[int] = mapped_column(
        Integer, default=0, nullable=False
    )

    reorder_level: Mapped[int] = mapped_column(
        Integer, default=10, nullable=False
    )

    created_at: Mapped[DateTime] = mapped_column(
        DateTime, server_default=func.now()
    )