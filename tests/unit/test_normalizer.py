from decimal import Decimal
import pytest
from pydantic import ValidationError
from app.ingestion.normalizer import normalize_product
from app.ingestion.validator import validate_canonical_product


def test_normalize_restaurant_item_and_modifiers():
    raw = {
        "item_id": "R-1", "item_name": "Pizza", "selling_price": 250,
        "available": True, "section": "Pizza",
        "modifiers": [{"group_name": "Size", "options": ["Regular", "Large"]}],
    }
    result = normalize_product("restaurant", raw)
    assert result.external_product_id == "R-1"
    assert result.product_type == "RESTAURANT_ITEM"
    assert result.price_amount == Decimal("250")
    assert result.modifiers[0].options[0].name == "Regular"


def test_normalize_supermarket_stock():
    result = normalize_product("supermarket", {
        "sku": "S-1", "name": "Milk", "price": "62.50", "stock": 7,
        "category_name": "Dairy",
    })
    assert result.is_available is True
    assert result.quantity == Decimal("7")


def test_normalize_convenience_out_of_stock():
    result = normalize_product("convenience", {
        "product_code": "C-1", "title": "Water", "amount": 20,
        "in_stock": False, "quantity": 0, "department": "Drinks",
    })
    assert result.is_available is False
    assert result.quantity == Decimal("0")


def test_missing_identifier_is_rejected():
    with pytest.raises(ValueError, match="identifier"):
        normalize_product("restaurant", {"item_name": "Nameless ID", "selling_price": 10})


def test_negative_price_fails_canonical_validation():
    with pytest.raises(ValidationError):
        validate_canonical_product({
            "external_product_id": "X1", "product_name": "Bad Price",
            "price_amount": -1, "category_name": "Test",
        })
