from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ProductCreate(BaseModel):
    sku: str = Field(min_length=2, max_length=30)
    name: str = Field(min_length=2, max_length=100)
    category: str = Field(min_length=2, max_length=50)
    unit_price: float = Field(gt=0)
    stock_quantity: int = Field(ge=0)
    reorder_level: int = Field(ge=0)


class ProductUpdate(BaseModel):
    sku: str | None = Field(default=None, min_length=2, max_length=30)
    name: str | None = Field(default=None, min_length=2, max_length=100)
    category: str | None = Field(default=None, min_length=2, max_length=50)
    unit_price: float | None = Field(default=None, gt=0)
    reorder_level: int | None = Field(default=None, ge=0)


class ProductResponse(BaseModel):
    id: int
    sku: str
    name: str
    category: str
    unit_price: float
    stock_quantity: int
    reorder_level: int
    created_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


class StockUpdate(BaseModel):
    stock_quantity: int = Field(ge=0)