from decimal import Decimal, InvalidOperation
from typing import Any
from app.schemas.product import CanonicalModifierGroup, CanonicalModifierOption, CanonicalProduct


def _decimal(value: Any, field_name: str) -> Decimal:
    try:
        return Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise ValueError(f"Invalid {field_name}: {value!r}") from exc


def normalize_product(provider_name: str, raw: dict) -> CanonicalProduct:
    """Convert provider-specific records into the shared catalog contract."""
    provider = provider_name.lower()
    if provider == "restaurant":
        external_id = raw.get("item_id")
        name = raw.get("item_name")
        price = raw.get("selling_price")
        category = raw.get("section", "Uncategorized")
        available = raw.get("available", True)
        quantity = None
        product_type = "RESTAURANT_ITEM"
        modifiers = []
        for group in raw.get("modifiers", []) or []:
            options = []
            for option in group.get("options", []):
                if isinstance(option, str):
                    options.append(CanonicalModifierOption(name=option))
                elif isinstance(option, dict):
                    options.append(CanonicalModifierOption(
                        name=option.get("name") or option.get("option_name"),
                        price_delta=_decimal(option.get("price_delta", 0), "modifier price"),
                    ))
            modifiers.append(CanonicalModifierGroup(
                name=group.get("group_name", "Options"),
                min_select=group.get("min_select", 0),
                max_select=group.get("max_select", 1),
                options=options,
            ))
        currency = raw.get("currency", "INR")
        sku = raw.get("sku") or str(external_id) if external_id is not None else None
        barcode = raw.get("barcode")
    elif provider == "supermarket":
        external_id = raw.get("sku")
        name = raw.get("name")
        price = raw.get("price")
        category = raw.get("category_name", "Uncategorized")
        quantity = _decimal(raw.get("stock", 0), "stock")
        available = quantity > 0
        product_type = "GROCERY_PRODUCT"
        modifiers = []
        currency = raw.get("currency", "INR")
        sku = str(external_id) if external_id is not None else None
        barcode = raw.get("barcode")
    elif provider == "convenience":
        external_id = raw.get("product_code")
        name = raw.get("title")
        price = raw.get("amount")
        category = raw.get("department", "Uncategorized")
        available = bool(raw.get("in_stock", False))
        quantity = _decimal(raw.get("quantity", 1 if available else 0), "quantity")
        product_type = "CONVENIENCE_PRODUCT"
        modifiers = []
        currency = raw.get("currency", "INR")
        sku = raw.get("sku") or (str(external_id) if external_id is not None else None)
        barcode = raw.get("barcode")
    else:
        raise ValueError(f"Unsupported provider: {provider_name}")

    if external_id is None:
        raise ValueError("External product identifier is missing.")
    if name is None:
        raise ValueError("Product name is missing.")
    return CanonicalProduct(
        external_product_id=str(external_id),
        product_name=str(name).strip(),
        category_name=str(category or "Uncategorized").strip(),
        price_amount=_decimal(price, "price"),
        currency=str(currency).upper(),
        is_available=bool(available),
        quantity=quantity,
        product_type=product_type,
        description=raw.get("description"),
        brand=raw.get("brand"),
        sku=sku,
        barcode=barcode,
        modifiers=modifiers,
    )
