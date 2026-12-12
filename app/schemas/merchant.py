import uuid
from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field


class MerchantCreate(BaseModel):
    merchant_name: str = Field(min_length=2, max_length=160)
    merchant_type: str = Field(default="retail", max_length=40)
    email: str | None = None
    phone: str | None = None


class MerchantRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    merchant_name: str
    merchant_type: str
    email: str | None
    phone: str | None
    status: str
    created_at: datetime


class StoreCreate(BaseModel):
    merchant_id: uuid.UUID
    store_name: str = Field(min_length=2, max_length=160)
    address: str | None = None
    city: str | None = None
    latitude: Decimal | None = Field(default=None, ge=-90, le=90)
    longitude: Decimal | None = Field(default=None, ge=-180, le=180)


class StoreRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    merchant_id: uuid.UUID
    store_name: str
    address: str | None
    city: str | None
    operating_status: str
    created_at: datetime
