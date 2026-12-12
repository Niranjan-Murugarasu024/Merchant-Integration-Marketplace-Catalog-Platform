from fastapi import FastAPI, Query

app = FastAPI(title="Mock Supermarket Merchant API", version="1.0.0")
PRODUCTS = [
    {"sku": "GROC-001", "name": "Organic Milk 1L", "price": 68.00, "stock": 45, "category_name": "Dairy", "currency": "INR", "brand": "Green Farm"},
    {"sku": "GROC-002", "name": "Brown Bread", "price": 48.00, "stock": 22, "category_name": "Bakery", "currency": "INR"},
    {"sku": "GROC-003", "name": "Farm Eggs 6 Pack", "price": 72.00, "stock": 0, "category_name": "Dairy", "currency": "INR"},
    {"sku": "GROC-004", "name": "Basmati Rice 1kg", "price": 145.00, "stock": 31, "category_name": "Staples", "currency": "INR"},
    {"sku": "GROC-005", "name": "Toor Dal 1kg", "price": 138.00, "stock": 18, "category_name": "Staples", "currency": "INR"},
    {"sku": "GROC-006", "name": "Apples 1kg", "price": 160.00, "stock": 12, "category_name": "Fruits", "currency": "INR"},
    {"sku": "GROC-007", "name": "Orange Juice 1L", "price": 110.00, "stock": 9, "category_name": "Beverages", "currency": "INR"},
]


@app.get("/health")
def health():
    return {"status": "ok", "provider": "supermarket"}


@app.get("/products")
def products(page: int = Query(1, ge=1), page_size: int = Query(3, ge=1, le=200)):
    start = (page - 1) * page_size
    data = PRODUCTS[start:start + page_size]
    next_page = page + 1 if start + page_size < len(PRODUCTS) else None
    return {"data": data, "page_info": {"current_page": page, "next_page": next_page, "total_records": len(PRODUCTS)}}
