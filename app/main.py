from datetime import datetime, timezone
from typing import Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

# ---------------------------------------------------------------------------
# App instantiation
# ---------------------------------------------------------------------------

app = FastAPI(
    title="Demo API Server",
    description=(
        "A showcase REST API with 22 endpoints across 10 resource domains.\n\n"
        "- **GET** endpoints return hardcoded/fake JSON data.\n"
        "- **POST** endpoints echo the request body back in the response.\n\n"
        "No auth, no database — pure demo."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

# Frozen at import time so responses are deterministic across requests.
_NOW = datetime.now(timezone.utc).isoformat()


def _now() -> str:
    """Return a fresh UTC timestamp string."""
    return datetime.now(timezone.utc).isoformat()


# ---------------------------------------------------------------------------
# Generic POST body model — accepts any JSON object
# ---------------------------------------------------------------------------

class AnyBody(BaseModel):
    model_config = {"extra": "allow"}


# ---------------------------------------------------------------------------
# Fake data — module-level constants
# ---------------------------------------------------------------------------

FAKE_USERS = [
    {"id": "u-001", "name": "Alice Sharma",  "email": "alice@example.com",  "role": "admin",   "created_at": _NOW},
    {"id": "u-002", "name": "Bob Tanaka",    "email": "bob@example.com",    "role": "editor",  "created_at": _NOW},
    {"id": "u-003", "name": "Clara Osei",    "email": "clara@example.com",  "role": "viewer",  "created_at": _NOW},
    {"id": "u-004", "name": "David Kim",     "email": "david@example.com",  "role": "editor",  "created_at": _NOW},
    {"id": "u-005", "name": "Eva Rossi",     "email": "eva@example.com",    "role": "viewer",  "created_at": _NOW},
]

FAKE_PRODUCTS = [
    {"id": "p-001", "sku": "SKU-001", "name": "Wireless Keyboard",    "price": 79.99,  "category": "Electronics", "in_stock": True},
    {"id": "p-002", "sku": "SKU-002", "name": "Ergonomic Mouse",      "price": 49.99,  "category": "Electronics", "in_stock": True},
    {"id": "p-003", "sku": "SKU-003", "name": "USB-C Hub 7-in-1",     "price": 34.99,  "category": "Accessories", "in_stock": False},
    {"id": "p-004", "sku": "SKU-004", "name": "Standing Desk Mat",    "price": 29.99,  "category": "Office",      "in_stock": True},
    {"id": "p-005", "sku": "SKU-005", "name": "Noise-Cancel Headset", "price": 129.99, "category": "Electronics", "in_stock": True},
]

FAKE_ORDERS = [
    {
        "id": "o-001", "user_id": "u-001", "status": "delivered",
        "total": 159.98, "items_count": 2, "placed_at": _NOW,
        "items": [
            {"sku": "SKU-001", "qty": 1, "price": 79.99},
            {"sku": "SKU-002", "qty": 1, "price": 49.99},
        ],
    },
    {
        "id": "o-002", "user_id": "u-002", "status": "processing",
        "total": 34.99, "items_count": 1, "placed_at": _NOW,
        "items": [
            {"sku": "SKU-003", "qty": 1, "price": 34.99},
        ],
    },
    {
        "id": "o-003", "user_id": "u-003", "status": "shipped",
        "total": 129.99, "items_count": 1, "placed_at": _NOW,
        "items": [
            {"sku": "SKU-005", "qty": 1, "price": 129.99},
        ],
    },
]

FAKE_INVENTORY = [
    {"sku": "SKU-001", "warehouse": "WH-EU-01", "qty_available": 150, "qty_reserved": 12, "last_updated": _NOW},
    {"sku": "SKU-002", "warehouse": "WH-EU-01", "qty_available": 230, "qty_reserved": 5,  "last_updated": _NOW},
    {"sku": "SKU-003", "warehouse": "WH-US-01", "qty_available": 0,   "qty_reserved": 0,  "last_updated": _NOW},
    {"sku": "SKU-004", "warehouse": "WH-EU-01", "qty_available": 88,  "qty_reserved": 3,  "last_updated": _NOW},
    {"sku": "SKU-005", "warehouse": "WH-US-01", "qty_available": 45,  "qty_reserved": 7,  "last_updated": _NOW},
]

FAKE_NOTIFICATIONS = [
    {"id": "n-001", "user_id": "u-001", "type": "order_update", "message": "Your order o-001 has been delivered.", "read": True,  "sent_at": _NOW},
    {"id": "n-002", "user_id": "u-002", "type": "promo",        "message": "Flash sale: 20% off electronics!",     "read": False, "sent_at": _NOW},
    {"id": "n-003", "user_id": "u-003", "type": "order_update", "message": "Your order o-003 has shipped.",        "read": False, "sent_at": _NOW},
    {"id": "n-004", "user_id": "u-004", "type": "account",      "message": "New login detected from Paris.",       "read": True,  "sent_at": _NOW},
]

FAKE_PAYMENTS = [
    {"id": "pay-001", "order_id": "o-001", "method": "credit_card", "amount": 159.98, "currency": "USD", "status": "captured", "processed_at": _NOW},
    {"id": "pay-002", "order_id": "o-002", "method": "paypal",      "amount": 34.99,  "currency": "USD", "status": "pending",  "processed_at": _NOW},
    {"id": "pay-003", "order_id": "o-003", "method": "apple_pay",   "amount": 129.99, "currency": "USD", "status": "captured", "processed_at": _NOW},
]

FAKE_EVENTS = [
    {"id": "ev-001", "type": "user.created",     "source": "auth-service",    "payload": {"user_id": "u-005"},         "occurred_at": _NOW},
    {"id": "ev-002", "type": "order.placed",     "source": "order-service",   "payload": {"order_id": "o-003"},        "occurred_at": _NOW},
    {"id": "ev-003", "type": "payment.captured", "source": "payment-service", "payload": {"payment_id": "pay-003"},    "occurred_at": _NOW},
    {"id": "ev-004", "type": "inventory.low",    "source": "warehouse-svc",   "payload": {"sku": "SKU-003", "qty": 0}, "occurred_at": _NOW},
]

# ---------------------------------------------------------------------------
# Health & Metrics  (domain: system)
# ---------------------------------------------------------------------------

@app.get("/health", tags=["System"], summary="Liveness / readiness probe")
async def health():
    """Returns a simple OK status — used by Kubernetes liveness and readiness probes."""
    return {"status": "ok", "timestamp": _now(), "version": "1.0.0"}


@app.get("/metrics", tags=["System"], summary="Runtime metrics snapshot")
async def get_metrics():
    """Returns a snapshot of fake runtime metrics."""
    return {
        "uptime_seconds": 86_412,
        "requests_total": 4_231,
        "requests_per_second": 1.8,
        "memory_mb": 143.6,
        "cpu_percent": 2.4,
        "timestamp": _now(),
    }


@app.post("/metrics/record", tags=["System"], summary="Record a custom metric")
async def record_metric(body: AnyBody):
    """Accepts a metric payload and echoes it back."""
    return {"message": "Metric recorded", "received": body.model_dump()}


# ---------------------------------------------------------------------------
# Users
# ---------------------------------------------------------------------------

@app.get("/users", tags=["Users"], summary="List all users")
async def list_users():
    return {"total": len(FAKE_USERS), "users": FAKE_USERS}


@app.get("/users/{user_id}", tags=["Users"], summary="Get a user by ID")
async def get_user(user_id: str):
    """Known IDs: u-001 … u-005"""
    user = next((u for u in FAKE_USERS if u["id"] == user_id), None)
    if not user:
        raise HTTPException(status_code=404, detail=f"User '{user_id}' not found")
    return {**user, "active": True, "last_seen": _now()}


@app.post("/users", tags=["Users"], summary="Create a user")
async def create_user(body: AnyBody):
    return {"message": "User created", "user": body.model_dump()}


# ---------------------------------------------------------------------------
# Products
# ---------------------------------------------------------------------------

@app.get("/products", tags=["Products"], summary="List all products")
async def list_products():
    return {"total": len(FAKE_PRODUCTS), "products": FAKE_PRODUCTS}


@app.get("/products/{product_id}", tags=["Products"], summary="Get a product by ID")
async def get_product(product_id: str):
    """Known IDs: p-001 … p-005"""
    product = next((p for p in FAKE_PRODUCTS if p["id"] == product_id), None)
    if not product:
        raise HTTPException(status_code=404, detail=f"Product '{product_id}' not found")
    return {**product, "updated_at": _now()}


@app.post("/products", tags=["Products"], summary="Create a product")
async def create_product(body: AnyBody):
    return {"message": "Product created", "product": body.model_dump()}


# ---------------------------------------------------------------------------
# Orders
# ---------------------------------------------------------------------------

@app.get("/orders", tags=["Orders"], summary="List all orders")
async def list_orders():
    summary = [{k: v for k, v in o.items() if k != "items"} for o in FAKE_ORDERS]
    return {"total": len(summary), "orders": summary}


@app.get("/orders/{order_id}", tags=["Orders"], summary="Get an order by ID")
async def get_order(order_id: str):
    """Known IDs: o-001 … o-003"""
    order = next((o for o in FAKE_ORDERS if o["id"] == order_id), None)
    if not order:
        raise HTTPException(status_code=404, detail=f"Order '{order_id}' not found")
    return order


@app.post("/orders", tags=["Orders"], summary="Place an order")
async def create_order(body: AnyBody):
    return {"message": "Order placed", "order": body.model_dump()}


# ---------------------------------------------------------------------------
# Inventory
# ---------------------------------------------------------------------------

@app.get("/inventory", tags=["Inventory"], summary="List inventory levels")
async def list_inventory():
    return {"total": len(FAKE_INVENTORY), "inventory": FAKE_INVENTORY}


@app.post("/inventory/adjust", tags=["Inventory"], summary="Adjust inventory")
async def adjust_inventory(body: AnyBody):
    return {"message": "Inventory adjusted", "adjustment": body.model_dump()}


# ---------------------------------------------------------------------------
# Notifications
# ---------------------------------------------------------------------------

@app.get("/notifications", tags=["Notifications"], summary="List notifications")
async def list_notifications():
    return {"total": len(FAKE_NOTIFICATIONS), "notifications": FAKE_NOTIFICATIONS}


@app.post("/notifications", tags=["Notifications"], summary="Queue a notification")
async def create_notification(body: AnyBody):
    return {"message": "Notification queued", "notification": body.model_dump()}


# ---------------------------------------------------------------------------
# Payments
# ---------------------------------------------------------------------------

@app.get("/payments", tags=["Payments"], summary="List payments")
async def list_payments():
    return {"total": len(FAKE_PAYMENTS), "payments": FAKE_PAYMENTS}


@app.post("/payments", tags=["Payments"], summary="Initiate a payment")
async def create_payment(body: AnyBody):
    return {"message": "Payment initiated", "payment": body.model_dump()}


# ---------------------------------------------------------------------------
# Reports
# ---------------------------------------------------------------------------

@app.get("/reports/summary", tags=["Reports"], summary="Monthly summary report")
async def reports_summary():
    return {
        "period": "2026-06",
        "revenue_usd": 94_200.50,
        "orders_total": 312,
        "orders_delivered": 289,
        "orders_cancelled": 14,
        "new_users": 47,
        "returning_users": 265,
        "top_product_sku": "SKU-001",
        "top_product_revenue_usd": 18_397.70,
        "generated_at": _now(),
    }


@app.post("/reports/generate", tags=["Reports"], summary="Generate a custom report")
async def generate_report(body: AnyBody):
    return {"message": "Report generation queued", "params": body.model_dump()}


# ---------------------------------------------------------------------------
# Events
# ---------------------------------------------------------------------------

@app.get("/events", tags=["Events"], summary="List domain events")
async def list_events():
    return {"total": len(FAKE_EVENTS), "events": FAKE_EVENTS}


@app.post("/events", tags=["Events"], summary="Publish an event")
async def publish_event(body: AnyBody):
    return {"message": "Event published", "event": body.model_dump()}
