from fastapi import FastAPI, Query

app = FastAPI(title="Mock Restaurant Merchant API", version="1.0.0")
ITEMS = [
    {"item_id": "REST-001", "item_name": "Margherita Pizza", "selling_price": 249.00, "available": True, "section": "Pizza", "currency": "INR", "modifiers": [{"group_name": "Size", "min_select": 1, "max_select": 1, "options": [{"name": "Regular", "price_delta": 0}, {"name": "Large", "price_delta": 80}]}]},
    {"item_id": "REST-002", "item_name": "Farmhouse Pizza", "selling_price": 329.00, "available": True, "section": "Pizza", "currency": "INR", "modifiers": [{"group_name": "Crust", "options": ["Classic", "Thin Crust"]}]},
    {"item_id": "REST-003", "item_name": "Garlic Bread", "selling_price": 119.00, "available": False, "section": "Sides", "currency": "INR"},
    {"item_id": "REST-004", "item_name": "Cold Coffee", "selling_price": 149.00, "available": True, "section": "Beverages", "currency": "INR"},
    {"item_id": "REST-005", "item_name": "Paneer Wrap", "selling_price": 179.00, "available": True, "section": "Wraps", "currency": "INR"},
    {"item_id": "REST-006", "item_name": "Chocolate Brownie", "selling_price": 99.00, "available": True, "section": "Desserts", "currency": "INR"},
    {"item_id": "REST-007", "item_name": "Veg Burger", "selling_price": 159.00, "available": True, "section": "Burgers", "currency": "INR"},
]


@app.get("/health")
def health():
    return {"status": "ok", "provider": "restaurant"}


@app.get("/menu-items")
def menu_items(page: int = Query(1, ge=1), page_size: int = Query(3, ge=1, le=200)):
    start = (page - 1) * page_size
    items = ITEMS[start:start + page_size]
    next_page = page + 1 if start + page_size < len(ITEMS) else None
    return {"items": items, "pagination": {"page": page, "next_page": next_page, "total": len(ITEMS)}}
