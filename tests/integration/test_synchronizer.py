from sqlalchemy import select
from app.ingestion.synchronizer import CatalogSynchronizer
from app.models.catalog import Menu, MenuItem, Category
from app.models.integration import IntegrationConnection, ExternalIDMapping, SyncRun
from app.models.inventory import Inventory
from app.models.merchant import Merchant
from app.models.product import Product, ProductVariant, StoreListing, Price
from app.models.store import Store


class FakeExtractor:
    def extract_all(self, connector):
        return [
            (1, {
                "item_id": "REST-TEST-001",
                "item_name": "Test Margherita",
                "selling_price": 250,
                "available": True,
                "section": "Pizza",
                "currency": "INR",
                "modifiers": [{"group_name": "Size", "options": ["Regular", "Large"]}],
            })
        ]


def test_sync_is_idempotent_and_persists_restaurant_catalog(db_session):
    merchant = Merchant(merchant_name="Sync Test Merchant", merchant_type="restaurant")
    db_session.add(merchant)
    db_session.flush()
    store = Store(merchant_id=merchant.id, store_name="Sync Test Store")
    db_session.add(store)
    db_session.flush()
    connection = IntegrationConnection(
        merchant_id=merchant.id,
        store_id=store.id,
        provider_name="restaurant",
        base_url="http://mock-restaurant",
        authentication_type="NONE",
        status="ACTIVE",
    )
    db_session.add(connection)
    db_session.commit()

    synchronizer = CatalogSynchronizer(extractor=FakeExtractor())
    first = synchronizer.run(db_session, connection.id)
    assert first.status == "SUCCEEDED"
    assert first.records_created == 1
    assert db_session.scalar(select(Product).where(Product.merchant_id == merchant.id)) is not None
    assert db_session.scalar(select(Inventory)) is not None
    assert db_session.scalar(select(Menu)) is not None
    assert db_session.scalar(select(MenuItem)) is not None
    assert db_session.scalar(select(ExternalIDMapping)) is not None

    second = synchronizer.run(db_session, connection.id)
    assert second.status == "SUCCEEDED"
    assert second.records_created == 0
    assert second.records_updated == 1
    assert len(db_session.scalars(select(Product)).all()) == 1
    assert len(db_session.scalars(select(ProductVariant)).all()) == 1
    assert len(db_session.scalars(select(StoreListing)).all()) == 1
    assert len(db_session.scalars(select(Price)).all()) == 1
    assert len(db_session.scalars(select(SyncRun)).all()) == 2
