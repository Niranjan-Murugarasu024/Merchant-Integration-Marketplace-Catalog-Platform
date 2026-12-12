import uuid
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.models.integration import SyncRun
from app.schemas.catalog import SyncRunRead

router = APIRouter(prefix="/sync-runs", tags=["Synchronization"])


@router.get("", response_model=list[SyncRunRead])
def list_sync_runs(
    connection_id: uuid.UUID | None = None,
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    query = select(SyncRun).order_by(SyncRun.started_at.desc()).limit(limit)
    if connection_id:
        query = query.where(SyncRun.connection_id == connection_id)
    return db.scalars(query).all()


@router.get("/{run_id}", response_model=SyncRunRead)
def get_sync_run(run_id: uuid.UUID, db: Session = Depends(get_db)):
    run = db.get(SyncRun, run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="Synchronization run not found.")
    return run
