import uuid
from datetime import datetime
from sqlalchemy import DateTime, String, func
from sqlalchemy import Uuid as UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database.base import Base


class Merchant(Base):
    __tablename__ = "merchants"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    merchant_name: Mapped[str] = mapped_column(String(160), nullable=False, index=True)
    merchant_type: Mapped[str] = mapped_column(String(40), nullable=False, default="retail")
    email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(40), nullable=True)
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="ACTIVE")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    stores = relationship("Store", back_populates="merchant", cascade="all, delete-orphan")
    catalogs = relationship("Catalog", back_populates="merchant", cascade="all, delete-orphan")
    products = relationship("Product", back_populates="merchant", cascade="all, delete-orphan")
    integrations = relationship("IntegrationConnection", back_populates="merchant", cascade="all, delete-orphan")
