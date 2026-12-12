def test_create_merchant_and_store(client):
    merchant_response = client.post("/api/v1/merchants", json={
        "merchant_name": "Test Merchant", "merchant_type": "retail"
    })
    assert merchant_response.status_code == 201
    merchant_id = merchant_response.json()["id"]

    store_response = client.post("/api/v1/stores", json={
        "merchant_id": merchant_id,
        "store_name": "Test Store",
        "city": "Coimbatore",
    })
    assert store_response.status_code == 201
    assert store_response.json()["merchant_id"] == merchant_id


def test_store_requires_valid_merchant(client):
    response = client.post("/api/v1/stores", json={
        "merchant_id": "00000000-0000-0000-0000-000000000001",
        "store_name": "Orphan Store",
    })
    assert response.status_code == 404
