import logging
import uuid
from datetime import datetime, timezone
from decimal import Decimal
import httpx
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.connectors.restaurant import RestaurantConnector
from app.connectors.supermarket import SupermarketConnector
from app.connectors.convenience import ConvenienceConnector
from app.core.config import settings
from app.core.exceptions import PermanentIntegrationError, RetryableIntegrationError
from app.ingestion.extractor import Extractor
from app.ingestion.normalizer import normalize_product
from app.ingestion.validator import validate_canonical_product, validation_error_message
from app.models.catalog import Menu, MenuSection, MenuItem, ModifierGroup, ModifierOption
from app.models.integration import (
    IntegrationConnection, ExternalIDMapping, SyncRun, RawIngestionRecord, SyncError,
)
from app.models.inventory import Inventory
from app.models.merchant import Merchant
from app.models.product import Product, ProductVariant, StoreListing, Price
from app.models.store import Store
from app.repositories.catalog_repository import get_or_create_catalog, get_or_create_category

logger = logging.getLogger(__name__)
CONNECTORS = {
    "restaurant": RestaurantConnector,
    "supermarket": SupermarketConnector,
    "convenience": ConvenienceConnector,
}


def _external_id(raw: dict) -> str | None:
    for key in ("item_id", "sku", "product_code", "external_product_id", "id"):
        value = raw.get(key)
        if value is not None:
            return str(value)
    return None


class CatalogSynchronizer:
    def __init__(self, extractor: Extractor | None = None):
        self.extractor = extractor or Extractor()

    def run(self, db: Session, connection_id: uuid.UUID) -> SyncRun:
        connection = db.get(IntegrationConnection, connection_id)
        if connection is None:
            raise ValueError("Integration connection not found.")
        if connection.status == "DISABLED":
            raise ValueError("Integration connection is disabled.")

        run = SyncRun(connection_id=connection.id, status="RUNNING")
        db.add(run)
        db.commit()
        db.refresh(run)

        try:
            if connection.provider_name not in CONNECTORS:
                raise PermanentIntegrationError(f"Unsupported provider: {connection.provider_name}")
            store = db.get(Store, connection.store_id) if connection.store_id else db.scalar(
                select(Store).where(Store.merchant_id == connection.merchant_id).order_by(Store.created_at).limit(1)
            )
            if store is None:
                raise PermanentIntegrationError("The integration must be associated with a valid store.")
            merchant = db.get(Merchant, connection.merchant_id)
            if merchant is None:
                raise PermanentIntegrationError("The integration's merchant no longer exists.")

            connector = CONNECTORS[connection.provider_name](connection.base_url)
            extracted = self.extractor.extract_all(connector)
            run.records_fetched = len(extracted)
            db.commit()

            for page_number, raw in extracted:
                raw_record = RawIngestionRecord(
                    sync_run_id=run.id,
                    external_record_id=_external_id(raw),
                    payload=raw,
                    processing_status="RECEIVED",
                )
                db.add(raw_record)
                db.flush()
                try:
                    canonical = validate_canonical_product(normalize_product(connection.provider_name, raw))
                    with db.begin_nested():
                        created = self._upsert_canonical_record(
                            db=db,
                            connection=connection,
                            merchant=merchant,
                            store=store,
                            canonical=canonical,
                        )
                        raw_record.processing_status = "PROCESSED"
                    if created:
                        run.records_created += 1
                    else:
                        run.records_updated += 1
                except Exception as exc:
                    raw_record.processing_status = "REJECTED"
                    run.records_rejected += 1
                    db.add(SyncError(
                        sync_run_id=run.id,
                        raw_record_id=raw_record.id,
                        error_type=type(exc).__name__,
                        message=validation_error_message(exc)[:4000],
                        retryable=isinstance(exc, (RetryableIntegrationError, httpx.TimeoutException, httpx.TransportError)),
                    ))
                    logger.exception("Record rejected connection_id=%s run_id=%s page=%s external_id=%s", connection.id, run.id, page_number, raw_record.external_record_id)
                db.commit()

            run.status = "PARTIAL" if run.records_rejected else "SUCCEEDED"
            run.completed_at = datetime.now(timezone.utc)
            connection.last_successful_sync = run.completed_at if run.records_created + run.records_updated > 0 or run.records_fetched == 0 else connection.last_successful_sync
            connection.status = "DEGRADED" if run.records_rejected else "ACTIVE"
            db.commit()
            db.refresh(run)
            return run

        except Exception as exc:
            db.rollback()
            run = db.get(SyncRun, run.id)
            connection = db.get(IntegrationConnection, connection_id)
            run.status = "FAILED"
            run.completed_at = datetime.now(timezone.utc)
            run.error_message = str(exc)[:4000]
            if isinstance(exc, PermanentIntegrationError):
                connection.status = "NEEDS_ATTENTION"
            db.add(SyncError(
                sync_run_id=run.id,
                error_type=type(exc).__name__,
                message=str(exc)[:4000],
                retryable=isinstance(exc, (RetryableIntegrationError, httpx.TimeoutException, httpx.TransportError)),
            ))
            db.commit()
            db.refresh(run)
            logger.exception("Synchronization failed connection_id=%s run_id=%s", connection_id, run.id)
            return run

    def _upsert_canonical_record(self, db: Session, connection, merchant, store, canonical) -> bool:
        catalog = get_or_create_catalog(db, merchant.id, store.id)
        category = get_or_create_category(db, catalog.id, canonical.category_name)

        mapping = db.scalar(select(ExternalIDMapping).where(
            ExternalIDMapping.connection_id == connection.id,
            ExternalIDMapping.entity_type == "PRODUCT",
            ExternalIDMapping.external_entity_id == canonical.external_product_id,
        ))
        product = db.get(Product, mapping.internal_entity_id) if mapping else None
        created_any = False
        if product is None:
            product = Product(
                merchant_id=merchant.id,
                category_id=category.id,
                product_name=canonical.product_name,
                description=canonical.description,
                brand=canonical.brand,
                product_type=canonical.product_type,
            )
            db.add(product)
            db.flush()
            created_any = True
            if mapping is None:
                db.add(ExternalIDMapping(
                    connection_id=connection.id,
                    entity_type="PRODUCT",
                    external_entity_id=canonical.external_product_id,
                    internal_entity_id=product.id,
                ))
            else:
                mapping.internal_entity_id = product.id
        else:
            product.product_name = canonical.product_name
            product.description = canonical.description
            product.brand = canonical.brand
            product.product_type = canonical.product_type
            product.category_id = category.id

        sku = canonical.sku or canonical.external_product_id
        variant = db.scalar(select(ProductVariant).where(
            ProductVariant.product_id == product.id,
            ProductVariant.sku == sku,
        ))
        if variant is None:
            variant = ProductVariant(
                product_id=product.id,
                sku=sku,
                barcode=canonical.barcode,
                variant_attributes={"source_provider": connection.provider_name},
            )
            db.add(variant)
            db.flush()
            created_any = True
        else:
            variant.barcode = canonical.barcode
            variant.variant_attributes = {"source_provider": connection.provider_name}

        listing = db.scalar(select(StoreListing).where(
            StoreListing.store_id == store.id,
            StoreListing.variant_id == variant.id,
        ))
        if listing is None:
            listing = StoreListing(
                store_id=store.id,
                catalog_id=catalog.id,
                variant_id=variant.id,
                listing_name=canonical.product_name,
            )
            db.add(listing)
            db.flush()
            created_any = True
        else:
            listing.catalog_id = catalog.id
            listing.listing_name = canonical.product_name

        current_price = db.scalar(select(Price).where(
            Price.listing_id == listing.id,
            Price.valid_to.is_(None),
        ).order_by(Price.valid_from.desc()).limit(1))
        if current_price is None or current_price.amount != canonical.price_amount or current_price.currency != canonical.currency:
            if current_price is not None:
                current_price.valid_to = datetime.now(timezone.utc)
            db.add(Price(
                listing_id=listing.id,
                amount=canonical.price_amount,
                currency=canonical.currency,
                valid_from=datetime.now(timezone.utc),
            ))
            created_any = True

        inventory = db.scalar(select(Inventory).where(Inventory.listing_id == listing.id))
        if inventory is None:
            inventory = Inventory(
                listing_id=listing.id,
                available_quantity=canonical.quantity,
                is_available=canonical.is_available,
            )
            db.add(inventory)
            created_any = True
        else:
            inventory.is_available = canonical.is_available
            if canonical.quantity is not None:
                inventory.available_quantity = canonical.quantity

        if canonical.product_type == "RESTAURANT_ITEM":
            self._upsert_menu_item(db, store.id, listing, canonical)
        return created_any

    @staticmethod
    def _upsert_menu_item(db: Session, store_id, listing, canonical) -> None:
        menu = db.scalar(select(Menu).where(Menu.store_id == store_id, Menu.menu_name == "Main Menu"))
        if menu is None:
            menu = Menu(store_id=store_id, menu_name="Main Menu")
            db.add(menu)
            db.flush()
        section = db.scalar(select(MenuSection).where(
            MenuSection.menu_id == menu.id,
            MenuSection.section_name == canonical.category_name,
        ))
        if section is None:
            section = MenuSection(menu_id=menu.id, section_name=canonical.category_name)
            db.add(section)
            db.flush()
        menu_item = db.scalar(select(MenuItem).where(MenuItem.listing_id == listing.id))
        if menu_item is None:
            menu_item = MenuItem(menu_section_id=section.id, listing_id=listing.id, display_name=canonical.product_name)
            db.add(menu_item)
            db.flush()
        else:
            menu_item.menu_section_id = section.id
            menu_item.display_name = canonical.product_name

        incoming_groups = {group.name: group for group in canonical.modifiers}
        existing_groups = db.scalars(select(ModifierGroup).where(ModifierGroup.menu_item_id == menu_item.id)).all()
        for existing in existing_groups:
            if existing.group_name not in incoming_groups:
                db.delete(existing)
        for name, group_data in incoming_groups.items():
            group = db.scalar(select(ModifierGroup).where(
                ModifierGroup.menu_item_id == menu_item.id,
                ModifierGroup.group_name == name,
            ))
            if group is None:
                group = ModifierGroup(
                    menu_item_id=menu_item.id,
                    group_name=name,
                    min_select=group_data.min_select,
                    max_select=group_data.max_select,
                )
                db.add(group)
                db.flush()
            else:
                group.min_select = group_data.min_select
                group.max_select = group_data.max_select
                for option in list(group.options):
                    db.delete(option)
            for option in group_data.options:
                db.add(ModifierOption(
                    modifier_group_id=group.id,
                    option_name=option.name,
                    price_delta=option.price_delta,
                ))
