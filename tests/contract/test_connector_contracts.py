import httpx
from app.connectors.restaurant import RestaurantConnector
from app.connectors.supermarket import SupermarketConnector
from app.connectors.convenience import ConvenienceConnector


def make_client(payload):
    def handler(request):
        return httpx.Response(200, json=payload)
    return httpx.Client(transport=httpx.MockTransport(handler))


def test_restaurant_response_contract():
    client = make_client({"items": [{"item_id": "1"}], "pagination": {"next_page": None}})
    records, next_page = RestaurantConnector("http://test").fetch_page(client, 1, 10)
    assert records[0]["item_id"] == "1"
    assert next_page is None
    client.close()


def test_supermarket_response_contract():
    client = make_client({"data": [{"sku": "1"}], "page_info": {"next_page": 2}})
    records, next_page = SupermarketConnector("http://test").fetch_page(client, 1, 10)
    assert records[0]["sku"] == "1"
    assert next_page == 2
    client.close()


def test_convenience_response_contract():
    client = make_client({"results": [{"product_code": "1"}], "next_page": None})
    records, next_page = ConvenienceConnector("http://test").fetch_page(client, 1, 10)
    assert records[0]["product_code"] == "1"
    assert next_page is None
    client.close()
