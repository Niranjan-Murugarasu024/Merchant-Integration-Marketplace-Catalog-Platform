from collections.abc import Callable, Iterator
import httpx
from app.core.config import settings
from app.core.exceptions import PermanentIntegrationError


PageFetcher = Callable[[httpx.Client, int, int], tuple[list[dict], int | None]]


def iter_pages(
    fetch_page: PageFetcher,
    client: httpx.Client,
    page_size: int | None = None,
    max_pages: int | None = None,
) -> Iterator[tuple[int, list[dict]]]:
    """Yield page number and records, protecting against looping cursors."""
    page_size = page_size or settings.default_page_size
    max_pages = max_pages or settings.max_pages_per_sync
    page = 1
    seen_pages: set[int] = set()
    while page is not None:
        if page in seen_pages:
            raise PermanentIntegrationError(f"Provider repeated pagination page {page}.")
        if len(seen_pages) >= max_pages:
            raise PermanentIntegrationError(f"Pagination exceeded configured limit of {max_pages} pages.")
        seen_pages.add(page)
        records, next_page = fetch_page(client, page, page_size)
        yield page, records
        if next_page is not None and (not isinstance(next_page, int) or next_page < 1):
            raise PermanentIntegrationError("Provider returned an invalid next-page value.")
        page = next_page
