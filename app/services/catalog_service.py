import uuid
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.product import Product
from app.repositories.catalog_repository import get_store_catalog


def list_catalog(db: Session, store_id: uuid.UUID, category: str | None, available: bool | None, limit: int, offset: int):
    return get_store_catalog(db, store_id, category, available, limit, offset)


def get_product(db: Session, product_id: uuid.UUID) -> Product | None:
    return db.scalar(select(Product).where(Product.id == product_id))
