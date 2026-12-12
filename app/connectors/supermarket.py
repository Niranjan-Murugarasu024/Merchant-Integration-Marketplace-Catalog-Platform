import httpx
from app.connectors.base import BaseConnector


class SupermarketConnector(BaseConnector):
    provider_name = "supermarket"

    def fetch_page(self, client: httpx.Client, page: int, page_size: int) -> tuple[list[dict], int | None]:
        payload = self._get_json(client, "/products", {"page": page, "page_size": page_size})
        records = payload.get("data", [])
        next_page = payload.get("page_info", {}).get("next_page")
        if not isinstance(records, list):
            raise ValueError("Supermarket API 'data' must be a list.")
        return records, next_page
