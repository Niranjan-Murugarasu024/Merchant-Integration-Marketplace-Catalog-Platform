import uuid
from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field, field_validator


class CanonicalModifierOption(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    price_delta: Decimal = Field(default=Decimal("0"), ge=0)


class CanonicalModifierGroup(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    min_select: int = Field(default=0, ge=0)
    max_select: int = Field(default=1, ge=1)
    options: list[CanonicalModifierOption] = Field(default_factory=list)


class CanonicalProduct(BaseModel):
    external_product_id: str = Field(min_length=1, max_length=180)
    product_name: str = Field(min_length=1, max_length=200)
    category_name: str = Field(default="Uncategorized", min_length=1, max_length=120)
    price_amount: Decimal = Field(ge=0, max_digits=12, decimal_places=2)
    currency: str = Field(default="INR", min_length=3, max_length=3)
    is_available: bool = True
    quantity: Decimal | None = Field(default=None, ge=0)
    product_type: str = Field(default="PRODUCT", max_length=50)
    description: str | None = None
    brand: str | None = None
    sku: str | None = Field(default=None, max_length=120)
    barcode: str | None = Field(default=None, max_length=120)
    modifiers: list[CanonicalModifierGroup] = Field(default_factory=list)

    @field_validator("currency")
    @classmethod
    def currency_uppercase(cls, value: str) -> str:
        return value.upper()


class ProductRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    merchant_id: uuid.UUID
    product_name: str
    description: str | None
    brand: str | None
    product_type: str
    status: str


class CatalogItemRead(BaseModel):
    listing_id: uuid.UUID
    product_id: uuid.UUID
    variant_id: uuid.UUID
    store_id: uuid.UUID
    product_name: str
    category_name: str | None
    sku: str
    price_amount: Decimal | None
    currency: str | None
    is_available: bool
    available_quantity: Decimal | None
