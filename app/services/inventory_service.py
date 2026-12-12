import uuid
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.inventory import Inventory
from app.models.product import StoreListing


def list_store_inventory(db: Session, store_id: uuid.UUID) -> list[dict]:
    rows = db.execute(
        select(Inventory, StoreListing)
        .join(StoreListing, Inventory.listing_id == StoreListing.id)
        .where(StoreListing.store_id == store_id)
        .order_by(Inventory.last_updated_at.desc())
    ).all()
    return [
        {
            "inventory_id": inventory.id,
            "listing_id": listing.id,
            "available_quantity": inventory.available_quantity,
            "is_available": inventory.is_available,
            "last_updated_at": inventory.last_updated_at,
        }
        for inventory, listing in rows
    ]
