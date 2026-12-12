"""Create demo merchants, stores and integration connections.

Run after the API and mock merchant containers are up:
    docker compose exec merchant-app python scripts/seed_demo.py
"""
from sqlalchemy import select
from app.database.session import SessionLocal
from app.models.merchant import Merchant
from app.models.store import Store
from app.models.integration import IntegrationConnection

DEMO = [
    ("Demo Restaurant Group", "restaurant", "Restaurant Demo Store", "http://restaurant-api:8001"),
    ("Demo Supermarket Group", "supermarket", "Supermarket Demo Store", "http://supermarket-api:8002"),
    ("Demo Convenience Group", "convenience", "Convenience Demo Store", "http://convenience-api:8003"),
]


def main() -> None:
    db = SessionLocal()
    try:
        for merchant_name, provider, store_name, base_url in DEMO:
            merchant = db.scalar(select(Merchant).where(Merchant.merchant_name == merchant_name))
            if merchant is None:
                merchant = Merchant(merchant_name=merchant_name, merchant_type=provider)
                db.add(merchant)
                db.flush()
            store = db.scalar(select(Store).where(Store.merchant_id == merchant.id, Store.store_name == store_name))
            if store is None:
                store = Store(merchant_id=merchant.id, store_name=store_name, city="Coimbatore")
                db.add(store)
                db.flush()
            connection = db.scalar(select(IntegrationConnection).where(
                IntegrationConnection.merchant_id == merchant.id,
                IntegrationConnection.provider_name == provider,
            ))
            if connection is None:
                db.add(IntegrationConnection(
                    merchant_id=merchant.id,
                    store_id=store.id,
                    provider_name=provider,
                    base_url=base_url,
                    authentication_type="NONE",
                    status="ACTIVE",
                ))
            else:
                connection.store_id = store.id
                connection.base_url = base_url
                connection.status = "ACTIVE"
        db.commit()
        print("Demo data is ready. List connections at GET /api/v1/integrations")
    finally:
        db.close()


if __name__ == "__main__":
    main()
