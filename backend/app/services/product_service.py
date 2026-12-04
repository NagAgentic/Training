from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import ProductRecord
from app.models import Product


def list_products(db: Session, search: str | None = None) -> list[Product]:
    statement = (
        select(ProductRecord)
        .where(ProductRecord.active.is_(True))
        .order_by(ProductRecord.id)
    )
    if search and search.strip():
        term = search.strip().casefold()
        statement = statement.where(
            func.lower(ProductRecord.name).contains(term, autoescape=True)
        )
    return [Product.model_validate(record) for record in db.scalars(statement).all()]


def get_product(db: Session, product_id: int) -> Product | None:
    record = db.get(ProductRecord, product_id)
    return Product.model_validate(record) if record is not None else None


def update_product_stock(
    db: Session, product_id: int, stock_quantity: int
) -> Product | None:
    statement = select(ProductRecord).where(
        ProductRecord.id == product_id,
        ProductRecord.active.is_(True),
    )
    record = db.scalar(statement)
    if record is None:
        return None

    record.stock_quantity = stock_quantity
    db.commit()
    db.refresh(record)
    return Product.model_validate(record)


def list_low_stock_products(db: Session, threshold: int = 5) -> list[Product]:
    statement = (
        select(ProductRecord)
        .where(
            ProductRecord.active.is_(True),
            ProductRecord.stock_quantity <= threshold,
        )
        .order_by(ProductRecord.id)
    )
    return [Product.model_validate(record) for record in db.scalars(statement).all()]
