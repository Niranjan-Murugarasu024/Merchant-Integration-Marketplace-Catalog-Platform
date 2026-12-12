import uuid
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.schemas.product import CatalogItemRead, ProductRead
from app.services.catalog_service import get_product, list_catalog

router = APIRouter(tags=["Catalog"])


@router.get("/stores/{store_id}/catalog", response_model=list[CatalogItemRead])
def get_store_catalog(
    store_id: uuid.UUID,
    category: str | None = None,
    available: bool | None = None,
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    return list_catalog(db, store_id, category, available, limit, offset)


@router.get("/products/{product_id}", response_model=ProductRead)
def get_product_by_id(product_id: uuid.UUID, db: Session = Depends(get_db)):
    product = get_product(db, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found.")
    return product
