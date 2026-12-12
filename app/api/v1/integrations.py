import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.models.integration import IntegrationConnection, SyncError
from app.schemas.catalog import IntegrationCreate, IntegrationRead, SyncRunRead
from app.services.integration_service import create_connection, get_connection, list_connections
from app.ingestion.synchronizer import CatalogSynchronizer

router = APIRouter(prefix="/integrations", tags=["Integrations"])
synchronizer = CatalogSynchronizer()


@router.post("", response_model=IntegrationRead, status_code=201)
def register_integration(payload: IntegrationCreate, db: Session = Depends(get_db)):
    try:
        return create_connection(db, payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("", response_model=list[IntegrationRead])
def get_integrations(db: Session = Depends(get_db)):
    return list_connections(db)


@router.post("/{connection_id}/sync", response_model=SyncRunRead)
def trigger_sync(connection_id: uuid.UUID, db: Session = Depends(get_db)):
    connection = get_connection(db, connection_id)
    if connection is None:
        raise HTTPException(status_code=404, detail="Integration connection not found.")
    try:
        return synchronizer.run(db, connection_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/{connection_id}/errors")
def get_integration_errors(connection_id: uuid.UUID, db: Session = Depends(get_db)):
    connection = get_connection(db, connection_id)
    if connection is None:
        raise HTTPException(status_code=404, detail="Integration connection not found.")
    errors = db.scalars(
        select(SyncError)
        .where(SyncError.sync_run.has(connection_id=connection_id))
        .order_by(SyncError.created_at.desc())
        .limit(200)
    ).all()
    return [
        {
            "id": error.id,
            "sync_run_id": error.sync_run_id,
            "raw_record_id": error.raw_record_id,
            "error_type": error.error_type,
            "message": error.message,
            "retryable": error.retryable,
            "resolved": error.resolved,
            "created_at": error.created_at,
        }
        for error in errors
    ]
