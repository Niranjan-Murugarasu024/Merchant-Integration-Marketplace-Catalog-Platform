import uuid
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.services.inventory_service import list_store_inventory

router = APIRouter(prefix="/stores", tags=["Inventory"])


@router.get("/{store_id}/inventory")
def get_inventory(store_id: uuid.UUID, db: Session = Depends(get_db)):
    return list_store_inventory(db, store_id)
