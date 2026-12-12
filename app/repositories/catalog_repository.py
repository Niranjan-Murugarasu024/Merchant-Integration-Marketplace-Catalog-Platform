from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.catalog import Catalog, Category
from app.models.product import Price, Product, ProductVariant, StoreListing
from app.models.inventory import Inventory


def get_or_create_catalog(db: Session, merchant_id, store_id) -> Catalog:
    query = select(Catalog).where(
        Catalog.merchant_id == merchant_id,
        Catalog.store_id == store_id,
        Catalog.catalog_type == "PRODUCT",
    )
    catalog = db.scalar(query)
    if catalog is None:
        catalog = Catalog(merchant_id=merchant_id, store_id=store_id, catalog_name="Primary Catalog", catalog_type="PRODUCT")
        db.add(catalog)
        db.flush()
    return catalog


def get_or_create_category(db: Session, catalog_id, name: str) -> Category:
    category_name = name.strip() or "Uncategorized"
    category = db.scalar(select(Category).where(Category.catalog_id == catalog_id, Category.category_name == category_name))
    if category is None:
        category = Category(catalog_id=catalog_id, category_name=category_name)
        db.add(category)
        db.flush()
    return category


def get_store_catalog(db: Session, store_id, category: str | None = None, available: bool | None = None, limit: int = 50, offset: int = 0) -> list[dict]:
    query = (
        select(StoreListing, ProductVariant, Product, Category, Inventory, Price)
        .join(ProductVariant, StoreListing.variant_id == ProductVariant.id)
        .join(Product, ProductVariant.product_id == Product.id)
        .outerjoin(Category, Product.category_id == Category.id)
        .outerjoin(Inventory, Inventory.listing_id == StoreListing.id)
        .outerjoin(Price, (Price.listing_id == StoreListing.id) & (Price.valid_to.is_(None)))
        .where(StoreListing.store_id == store_id)
        .order_by(Product.product_name)
        .limit(limit)
        .offset(offset)
    )
    if category:
        query = query.where(Category.category_name.ilike(f"%{category}%"))
    if available is not None:
        query = query.where(Inventory.is_available.is_(available))
    rows = db.execute(query).all()
    results = []
    for listing, variant, product, category_obj, inventory, price in rows:
        results.append({
            "listing_id": listing.id,
            "product_id": product.id,
            "variant_id": variant.id,
            "store_id": listing.store_id,
            "product_name": listing.listing_name or product.product_name,
            "category_name": category_obj.category_name if category_obj else None,
            "sku": variant.sku,
            "price_amount": price.amount if price else None,
            "currency": price.currency if price else None,
            "is_available": inventory.is_available if inventory else False,
            "available_quantity": inventory.available_quantity if inventory else None,
        })
    return results
