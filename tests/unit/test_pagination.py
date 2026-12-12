import httpx
from app.ingestion.pagination import iter_pages


def test_pagination_fetches_all_pages():
    pages = {
        1: ([{"id": "1"}], 2),
        2: ([{"id": "2"}], None),
    }
    def fetch_page(client, page, page_size):
        return pages[page]
    with httpx.Client() as client:
        results = list(iter_pages(fetch_page, client, page_size=1, max_pages=5))
    assert [page for page, _ in results] == [1, 2]
    assert results[1][1][0]["id"] == "2"
