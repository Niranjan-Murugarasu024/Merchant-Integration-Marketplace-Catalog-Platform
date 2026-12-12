import httpx
from app.core.config import settings
from app.ingestion.pagination import iter_pages


class Extractor:
    def extract_all(self, connector) -> list[tuple[int, dict]]:
        extracted: list[tuple[int, dict]] = []
        timeout = httpx.Timeout(settings.http_timeout_seconds)
        with httpx.Client(timeout=timeout, follow_redirects=True) as client:
            for page_number, records in iter_pages(connector.fetch_page, client):
                extracted.extend((page_number, record) for record in records)
        return extracted
