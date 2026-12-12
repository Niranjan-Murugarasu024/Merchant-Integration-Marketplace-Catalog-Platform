import httpx
from app.connectors.base import BaseConnector


class RestaurantConnector(BaseConnector):
    provider_name = "restaurant"

    def fetch_page(self, client: httpx.Client, page: int, page_size: int) -> tuple[list[dict], int | None]:
        payload = self._get_json(client, "/menu-items", {"page": page, "page_size": page_size})
        records = payload.get("items", [])
        next_page = payload.get("pagination", {}).get("next_page")
        if not isinstance(records, list):
            raise ValueError("Restaurant API 'items' must be a list.")
        return records, next_page
