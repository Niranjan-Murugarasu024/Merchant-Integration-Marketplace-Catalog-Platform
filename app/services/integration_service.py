import uuid
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.integration import IntegrationConnection
from app.models.merchant import Merchant
from app.models.store import Store
from app.schemas.catalog import IntegrationCreate

SUPPORTED_PROVIDERS = {"restaurant", "supermarket", "convenience"}


def create_connection(db: Session, payload: IntegrationCreate) -> IntegrationConnection:
    merchant = db.get(Merchant, payload.merchant_id)
    if merchant is None:
        raise ValueError("Merchant does not exist.")
    if payload.store_id is not None:
        store = db.get(Store, payload.store_id)
        if store is None or store.merchant_id != payload.merchant_id:
            raise ValueError("Store does not exist or does not belong to the specified merchant.")
    provider = payload.provider_name.lower()
    if provider not in SUPPORTED_PROVIDERS:
        raise ValueError(f"Unsupported provider. Choose one of: {', '.join(sorted(SUPPORTED_PROVIDERS))}.")
    connection = IntegrationConnection(
        merchant_id=payload.merchant_id,
        store_id=payload.store_id,
        provider_name=provider,
        base_url=str(payload.base_url).rstrip("/"),
        authentication_type=payload.authentication_type.upper(),
        secret_ref=payload.secret_ref,
    )
    db.add(connection)
    db.commit()
    db.refresh(connection)
    return connection


def get_connection(db: Session, connection_id: uuid.UUID) -> IntegrationConnection | None:
    return db.scalar(select(IntegrationConnection).where(IntegrationConnection.id == connection_id))


def list_connections(db: Session) -> list[IntegrationConnection]:
    return list(db.scalars(select(IntegrationConnection).order_by(IntegrationConnection.created_at.desc())).all())
