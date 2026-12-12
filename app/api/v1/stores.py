import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.models.merchant import Merchant
from app.models.store import Store
from app.schemas.merchant import StoreCreate, StoreRead

router = APIRouter(prefix="/stores", tags=["Stores"])


@router.post("", response_model=StoreRead, status_code=201)
def create_store(payload: StoreCreate, db: Session = Depends(get_db)):
    merchant = db.get(Merchant, payload.merchant_id)
    if merchant is None:
        raise HTTPException(status_code=404, detail="Merchant not found.")
    store = Store(**payload.model_dump())
    db.add(store)
    db.commit()
    db.refresh(store)
    return store


@router.get("", response_model=list[StoreRead])
def list_stores(merchant_id: uuid.UUID | None = None, db: Session = Depends(get_db)):
    query = select(Store).order_by(Store.created_at.desc())
    if merchant_id:
        query = query.where(Store.merchant_id == merchant_id)
    return db.scalars(query).all()


@router.get("/{store_id}", response_model=StoreRead)
def get_store(store_id: uuid.UUID, db: Session = Depends(get_db)):
    store = db.get(Store, store_id)
    if store is None:
        raise HTTPException(status_code=404, detail="Store not found.")
    return store
