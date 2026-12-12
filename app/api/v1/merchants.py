import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.models.merchant import Merchant
from app.schemas.merchant import MerchantCreate, MerchantRead

router = APIRouter(prefix="/merchants", tags=["Merchants"])


@router.post("", response_model=MerchantRead, status_code=201)
def create_merchant(payload: MerchantCreate, db: Session = Depends(get_db)):
    merchant = Merchant(**payload.model_dump())
    db.add(merchant)
    db.commit()
    db.refresh(merchant)
    return merchant


@router.get("", response_model=list[MerchantRead])
def list_merchants(db: Session = Depends(get_db)):
    return db.scalars(select(Merchant).order_by(Merchant.created_at.desc())).all()


@router.get("/{merchant_id}", response_model=MerchantRead)
def get_merchant(merchant_id: uuid.UUID, db: Session = Depends(get_db)):
    merchant = db.get(Merchant, merchant_id)
    if merchant is None:
        raise HTTPException(status_code=404, detail="Merchant not found.")
    return merchant
