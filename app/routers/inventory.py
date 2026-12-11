from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Product
from app.schemas import StockUpdate, ProductResponse

router = APIRouter(prefix="/inventory", tags=["Inventory"])


@router.get("/low-stock", response_model=list[ProductResponse])
def get_low_stock_products(db: Session = Depends(get_db)):

    statement = select(Product).where(
        Product.stock_quantity <= Product.reorder_level
    )

    return db.scalars(statement).all()


@router.patch("/{product_id}", response_model=ProductResponse)
def update_inventory(
    product_id: int,
    stock: StockUpdate,
    db: Session = Depends(get_db)
):

    product = db.get(Product, product_id)

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    product.stock_quantity = stock.stock_quantity

    db.commit()
    db.refresh(product)

    return product