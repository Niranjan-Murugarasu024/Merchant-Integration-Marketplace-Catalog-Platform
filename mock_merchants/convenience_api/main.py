from fastapi import FastAPI, Query

app = FastAPI(title="Mock Convenience Merchant API", version="1.0.0")
CATALOG = [
    {"product_code": "CONV-001", "title": "Orange Juice 500ml", "amount": 55.00, "in_stock": True, "quantity": 14, "department": "Beverages", "currency": "INR"},
    {"product_code": "CONV-002", "title": "Potato Chips", "amount": 30.00, "in_stock": True, "quantity": 40, "department": "Snacks", "currency": "INR"},
    {"product_code": "CONV-003", "title": "Bottled Water 1L", "amount": 20.00, "in_stock": True, "quantity": 80, "department": "Beverages", "currency": "INR"},
    {"product_code": "CONV-004", "title": "Dark Chocolate", "amount": 95.00, "in_stock": False, "quantity": 0, "department": "Snacks", "currency": "INR"},
    {"product_code": "CONV-005", "title": "Instant Noodles", "amount": 18.00, "in_stock": True, "quantity": 55, "department": "Pantry", "currency": "INR"},
    {"product_code": "CONV-006", "title": "Energy Drink", "amount": 110.00, "in_stock": True, "quantity": 11, "department": "Beverages", "currency": "INR"},
]


@app.get("/health")
def health():
    return {"status": "ok", "provider": "convenience"}


@app.get("/catalog")
def catalog(page: int = Query(1, ge=1), page_size: int = Query(3, ge=1, le=200)):
    start = (page - 1) * page_size
    results = CATALOG[start:start + page_size]
    next_page = page + 1 if start + page_size < len(CATALOG) else None
    return {"results": results, "next_page": next_page, "page": page}
