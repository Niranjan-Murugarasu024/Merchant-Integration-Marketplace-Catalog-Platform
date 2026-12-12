import uuid
from datetime import datetime
from decimal import Decimal
from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, Numeric, String, UniqueConstraint, func
from sqlalchemy import Uuid as UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database.base import Base


class Catalog(Base):
    __tablename__ = "catalogs"
    __table_args__ = (UniqueConstraint("merchant_id", "store_id", "catalog_type", name="uq_catalog_merchant_store_type"),)

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    merchant_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("merchants.id", ondelete="CASCADE"), nullable=False)
    store_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("stores.id", ondelete="CASCADE"), nullable=True)
    catalog_name: Mapped[str] = mapped_column(String(160), nullable=False)
    catalog_type: Mapped[str] = mapped_column(String(40), nullable=False, default="PRODUCT")
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="ACTIVE")
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    merchant = relationship("Merchant", back_populates="catalogs")
    store = relationship("Store", back_populates="catalogs")
    categories = relationship("Category", back_populates="catalog", cascade="all, delete-orphan")
    listings = relationship("StoreListing", back_populates="catalog")


class Category(Base):
    __tablename__ = "categories"
    __table_args__ = (UniqueConstraint("catalog_id", "category_name", name="uq_category_catalog_name"),)

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    catalog_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("catalogs.id", ondelete="CASCADE"), nullable=False)
    parent_category_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("categories.id", ondelete="SET NULL"), nullable=True)
    category_name: Mapped[str] = mapped_column(String(120), nullable=False)
    description: Mapped[str | None] = mapped_column(String(500), nullable=True)
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="ACTIVE")

    catalog = relationship("Catalog", back_populates="categories")
    parent = relationship("Category", remote_side=[id], back_populates="children")
    children = relationship("Category", back_populates="parent")
    products = relationship("Product", back_populates="category")


class Menu(Base):
    __tablename__ = "menus"
    __table_args__ = (UniqueConstraint("store_id", "menu_name", name="uq_menu_store_name"),)

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    store_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("stores.id", ondelete="CASCADE"), nullable=False)
    menu_name: Mapped[str] = mapped_column(String(160), nullable=False, default="Main Menu")
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="ACTIVE")
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    store = relationship("Store", back_populates="menus")
    sections = relationship("MenuSection", back_populates="menu", cascade="all, delete-orphan")


class MenuSection(Base):
    __tablename__ = "menu_sections"
    __table_args__ = (UniqueConstraint("menu_id", "section_name", name="uq_menu_section_name"),)

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    menu_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("menus.id", ondelete="CASCADE"), nullable=False)
    section_name: Mapped[str] = mapped_column(String(120), nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    menu = relationship("Menu", back_populates="sections")
    items = relationship("MenuItem", back_populates="section", cascade="all, delete-orphan")


class MenuItem(Base):
    __tablename__ = "menu_items"
    __table_args__ = (UniqueConstraint("menu_section_id", "listing_id", name="uq_menu_item_section_listing"),)

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    menu_section_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("menu_sections.id", ondelete="CASCADE"), nullable=False)
    listing_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("store_listings.id", ondelete="CASCADE"), nullable=False)
    display_name: Mapped[str] = mapped_column(String(160), nullable=False)
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="ACTIVE")

    section = relationship("MenuSection", back_populates="items")
    listing = relationship("StoreListing")
    modifier_groups = relationship("ModifierGroup", back_populates="menu_item", cascade="all, delete-orphan")


class ModifierGroup(Base):
    __tablename__ = "modifier_groups"
    __table_args__ = (UniqueConstraint("menu_item_id", "group_name", name="uq_modifier_group_item_name"),)

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    menu_item_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("menu_items.id", ondelete="CASCADE"), nullable=False)
    group_name: Mapped[str] = mapped_column(String(120), nullable=False)
    min_select: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    max_select: Mapped[int] = mapped_column(Integer, nullable=False, default=1)

    menu_item = relationship("MenuItem", back_populates="modifier_groups")
    options = relationship("ModifierOption", back_populates="group", cascade="all, delete-orphan")


class ModifierOption(Base):
    __tablename__ = "modifier_options"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    modifier_group_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("modifier_groups.id", ondelete="CASCADE"), nullable=False)
    option_name: Mapped[str] = mapped_column(String(120), nullable=False)
    price_delta: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=0)
    is_available: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    group = relationship("ModifierGroup", back_populates="options")
