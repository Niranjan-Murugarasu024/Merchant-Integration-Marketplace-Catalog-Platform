import httpx
from app.connectors.base import BaseConnector


class ConvenienceConnector(BaseConnector):
    provider_name = "convenience"

    def fetch_page(self, client: httpx.Client, page: int, page_size: int) -> tuple[list[dict], int | None]:
        payload = self._get_json(client, "/catalog", {"page": page, "page_size": page_size})
        records = payload.get("results", [])
        next_page = payload.get("next_page")
        if not isinstance(records, list):
            raise ValueError("Convenience API 'results' must be a list.")
        return records, next_page
