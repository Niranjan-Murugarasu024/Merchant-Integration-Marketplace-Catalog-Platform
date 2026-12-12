from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Merchant Integration & Marketplace Catalog Platform"
    api_v1_prefix: str = "/api/v1"
    database_url: str = "postgresql+psycopg://catalog:catalog@localhost:5432/catalog_db"
    auto_create_tables: bool = True
    log_level: str = "INFO"
    http_timeout_seconds: float = 15.0
    http_max_retries: int = 3
    http_backoff_seconds: float = 0.5
    max_pages_per_sync: int = 500
    default_page_size: int = 100

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
