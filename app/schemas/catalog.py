import uuid
from datetime import datetime
from pydantic import AnyHttpUrl, BaseModel, ConfigDict, Field


class IntegrationCreate(BaseModel):
    merchant_id: uuid.UUID
    store_id: uuid.UUID | None = None
    provider_name: str = Field(pattern="^(restaurant|supermarket|convenience)$")
    base_url: AnyHttpUrl
    authentication_type: str = "NONE"
    secret_ref: str | None = None


class IntegrationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    merchant_id: uuid.UUID
    store_id: uuid.UUID | None
    provider_name: str
    base_url: str
    authentication_type: str
    status: str
    last_successful_sync: datetime | None
    created_at: datetime


class SyncRunRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    connection_id: uuid.UUID
    started_at: datetime
    completed_at: datetime | None
    status: str
    records_fetched: int
    records_created: int
    records_updated: int
    records_rejected: int
    error_message: str | None
