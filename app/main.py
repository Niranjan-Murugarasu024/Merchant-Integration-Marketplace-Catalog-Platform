from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.api.v1 import merchants, stores, catalog, inventory, integrations, sync_runs
from app.core.config import settings
from app.core.logging import configure_logging
from app.database.session import init_db

configure_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):
    if settings.auto_create_tables:
        init_db()
    yield


app = FastAPI(
    title=settings.app_name,
    description="A reference implementation for merchant API integration and marketplace catalog synchronization.",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(merchants.router, prefix=settings.api_v1_prefix)
app.include_router(stores.router, prefix=settings.api_v1_prefix)
app.include_router(catalog.router, prefix=settings.api_v1_prefix)
app.include_router(inventory.router, prefix=settings.api_v1_prefix)
app.include_router(integrations.router, prefix=settings.api_v1_prefix)
app.include_router(sync_runs.router, prefix=settings.api_v1_prefix)


@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok", "service": "merchant-integration-platform"}


@app.get("/", include_in_schema=False)
def root():
    return {"message": "Merchant Integration Platform is running", "docs": "/docs"}
