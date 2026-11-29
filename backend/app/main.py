from fastapi import FastAPI, HTTPException, Request, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
import sqlite3
import os
import uuid
import hmac
import hashlib
import base64
import time
import json
import urllib.request
import urllib.parse
import urllib.error
from sqlalchemy.orm import Session
from backend.app.api.v1.devices import router as devices_router
from backend.app.api.v1.products import router as products_router
from backend.app.database.connection import get_db
from backend.app.models.product import Product
from backend.app.models.order import Order, Entitlement


def ensure_database_schema():
    from backend.app.database.connection import default_database

    if not default_database.is_file():
        return

    connection = sqlite3.connect(default_database)
    try:
        columns = {
            row[1]
            for row in connection.execute("PRAGMA table_info(product_devices)")
        }
        if "updated_at" not in columns:
            connection.execute(
                "ALTER TABLE product_devices "
                "ADD COLUMN updated_at TIMESTAMP"
            )
            connection.commit()

        entitlement_columns = {
            row[1]
            for row in connection.execute("PRAGMA table_info(entitlements)")
        }
        order_item_columns = {
            row[1]
            for row in connection.execute("PRAGMA table_info(order_items)")
        }
        if "updated_at" not in entitlement_columns:
            connection.execute(
                "ALTER TABLE entitlements "
                "ADD COLUMN updated_at TIMESTAMP"
            )
            connection.commit()

        connection.execute(
            "UPDATE products SET "
            "title = 'Complete Free Fire Sensi Bundle', "
            "slug = 'complete-free-fire-sensi-bundle', "
            "description = 'One complete sensitivity bundle for supported iPhone and Android devices.', "
            "price_inr = 100000, price_usd = 10000, original_price_inr = NULL "
            "WHERE slug = 'complete-free-fire-sensi-bundle'"
        )
        keep = connection.execute(
            "SELECT id FROM products "
            "WHERE slug = 'complete-free-fire-sensi-bundle' LIMIT 1"
        ).fetchone()
        if not keep:
            keep = connection.execute(
                "SELECT id FROM products ORDER BY created_at LIMIT 1"
            ).fetchone()
            if keep:
                connection.execute(
                    "UPDATE products SET "
                    "title = 'Complete Free Fire Sensi Bundle', "
                    "slug = 'complete-free-fire-sensi-bundle', "
                    "description = 'One complete sensitivity bundle for supported iPhone and Android devices.', "
                    "price_inr = 100000, price_usd = 10000, original_price_inr = NULL "
                    "WHERE id = ?", (keep[0],)
                )
        if keep:
            keep_id = keep[0]
            if "product_id" in entitlement_columns:
                connection.execute(
                    "UPDATE entitlements SET product_id = ? "
                    "WHERE product_id != ?", (keep_id, keep_id)
                )
            if "product_id" in order_item_columns:
                connection.execute(
                    "UPDATE order_items SET product_id = ? "
                    "WHERE product_id != ?", (keep_id, keep_id)
                )
            connection.execute(
                "DELETE FROM product_devices "
                "WHERE product_id != ?", (keep_id,)
            )
            connection.execute(
                "DELETE FROM products "
                "WHERE id != ?", (keep_id,)
            )
            device_ids = connection.execute("SELECT id FROM devices").fetchall()
            for (device_id,) in device_ids:
                exists = connection.execute(
                    "SELECT 1 FROM product_devices "
                    "WHERE product_id = ? AND device_id = ?",
                    (keep_id, device_id),
                ).fetchone()
                if not exists:
                    connection.execute(
                        "INSERT INTO product_devices "
                        "(id, product_id, device_id, compatibility, created_at, updated_at) "
                        "VALUES (?, ?, ?, 'verified', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)",
                        (str(uuid.uuid4()), keep_id, device_id),
                    )
        connection.commit()
    finally:
        connection.close()


ensure_database_schema()

GOOGLE_CLIENT_ID = os.getenv(
    "GOOGLE_CLIENT_ID",
    "519873744652-v50qii36tf9luq5u21ch97tvf4lt03jc.apps.googleusercontent.com",
)
WHOP_PLAN_ID = os.getenv("WHOP_PLAN_BUNDLE", "plan_ln3B3QRZLyfJf")
WHOP_BIZ_ACCOUNT_ID = os.getenv("WHOP_BIZ_ACCOUNT_ID", "biz_VGWhzRgrcA4avW")
WHOP_WEBHOOK_SECRET = os.getenv("WHOP_WEBHOOK_SECRET", "")

app = FastAPI(
    title="Sensi Store API",
    description="Backend API for Free Fire Sensitivity Digital Marketplace",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(devices_router, prefix="/api/v1")
app.include_router(products_router, prefix="/api/v1")

@app.get("/healthz")
def healthz():
    return {"status": "ok", "service": "sensi-store-api", "version": "1.0.0"}


@app.post("/api/v1/auth/google")
async def google_auth(request: Request):
    payload = await request.json()
    id_token = payload.get("id_token", "")
    if not GOOGLE_CLIENT_ID:
        raise HTTPException(status_code=503, detail="Google sign-in is not configured")
    if not id_token:
        raise HTTPException(status_code=400, detail="Google ID token is required")

    try:
        url = "https://oauth2.googleapis.com/tokeninfo?" + urllib.parse.urlencode({"id_token": id_token})
        with urllib.request.urlopen(url, timeout=5) as response:
            claims = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        status_code = 401 if exc.code in (400, 401) else 503
        detail = "Google sign-in token is invalid" if status_code == 401 else "Google sign-in is temporarily unavailable"
        raise HTTPException(status_code=status_code, detail=detail) from exc
    except (urllib.error.URLError, TimeoutError) as exc:
        raise HTTPException(status_code=503, detail="Google sign-in is temporarily unavailable") from exc
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise HTTPException(status_code=503, detail="Google returned an invalid token response") from exc

    try:
        token_expiry = int(claims.get("exp", "0"))
    except (TypeError, ValueError):
        token_expiry = 0

    if (
        claims.get("aud") != GOOGLE_CLIENT_ID
        or claims.get("iss") not in ("accounts.google.com", "https://accounts.google.com")
        or claims.get("email_verified") not in (True, "true")
        or not claims.get("sub")
        or not claims.get("email")
        or token_expiry <= int(time.time())
    ):
        raise HTTPException(status_code=401, detail="Google sign-in token is invalid")

    return {
        "google_sub": claims["sub"],
        "email": claims["email"],
        "name": claims.get("name") or claims["email"],
        "picture": claims.get("picture"),
    }


@app.post("/api/v1/orders/initiate")
async def initiate_order(request: Request, db: Session = Depends(get_db)):
    payload = await request.json()
    product = db.query(Product).filter(
        Product.slug == "complete-free-fire-sensi-bundle",
        Product.is_published == True,
    ).first()
    if not product:
        raise HTTPException(status_code=503, detail="The $100 product is not configured")

    order = Order(
        order_number=f"SENSI-{uuid.uuid4().hex[:10].upper()}",
        customer_email=payload.get("email", "customer@sensistore.com"),
        customer_name=payload.get("name", "Gamer"),
        selected_device=payload.get("device", "Universal"),
        currency="USD",
        total_amount=10000,
        status="pending",
        payment_provider="whop",
    )
    db.add(order)
    db.flush()

    entitlement = Entitlement(
        order_id=order.id,
        product_id=product.id,
        customer_email=order.customer_email,
        download_token=f"pending_{uuid.uuid4().hex}",
        max_downloads=10,
        is_active="pending",
    )
    db.add(entitlement)
    db.commit()
    db.refresh(order)

    return {
        "order_id": order.id,
        "order_number": order.order_number,
        "status": "pending",
        "product_code": "bundle",
        "total_amount": 10000,
        "plan_id": WHOP_PLAN_ID,
    }


def verify_whop_webhook(raw_body: bytes, request: Request) -> bool:
    if not WHOP_WEBHOOK_SECRET:
        return False

    msg_id = request.headers.get("webhook-id")
    timestamp = request.headers.get("webhook-timestamp")
    signature_header = request.headers.get("webhook-signature")
    if not (msg_id and timestamp and signature_header):
        return False
    try:
        if abs(int(time.time()) - int(timestamp)) > 300:
            return False
    except ValueError:
        return False

    signed_payload = f"{msg_id}.{timestamp}.".encode("utf-8") + raw_body
    expected = hmac.new(
        WHOP_WEBHOOK_SECRET.encode("utf-8"),
        signed_payload,
        hashlib.sha256,
    ).digest()
    for entry in signature_header.split(" "):
        version, _, signature = entry.partition(",")
        if version != "v1" or not signature:
            continue
        try:
            if hmac.compare_digest(base64.b64decode(signature), expected):
                return True
        except Exception:
            continue
    return False


@app.post("/api/v1/webhooks/whop")
async def whop_webhook(request: Request, db: Session = Depends(get_db)):
    raw_body = await request.body()
    if not verify_whop_webhook(raw_body, request):
        raise HTTPException(status_code=401, detail="Invalid webhook signature")

    payload = json.loads(raw_body.decode("utf-8"))
    event_type = payload.get("type") or payload.get("action")
    data = payload.get("data", {})
    payment = data.get("payment", data)
    if event_type not in ("payment.succeeded", "payment.updated") and payment.get("status") != "succeeded":
        return {"received": True, "event": event_type}

    metadata = payment.get("metadata", {}) or {}
    order_id = metadata.get("order_id") or metadata.get("orderId")
    if not order_id:
        return {"status": "acknowledged_no_order_id"}

    payment_variant = (
        payment.get("variant_id")
        or payment.get("plan_id")
        or data.get("variant_id")
    )
    if payment_variant != WHOP_PLAN_ID:
        return {"status": "payment_plan_mismatch"}

    order = db.query(Order).filter(
        (Order.id == order_id) | (Order.order_number == order_id)
    ).first()
    if not order:
        return {"status": "order_not_found"}
    if order.status == "paid":
        return {"status": "already_fulfilled"}

    order.status = "paid"
    order.payment_provider = "whop"
    order.payment_reference = payment.get("id")
    for entitlement in order.entitlements:
        entitlement.download_token = f"tok_whop_{uuid.uuid4().hex}"
        entitlement.is_active = "active"
    db.commit()
    return {"received": True, "status": "paid"}

@app.get("/")
def root():
    index_file = Path(__file__).resolve().parents[2] / "frontend" / "dist" / "index.html"
    if index_file.is_file():
        return FileResponse(index_file)
    return {
        "message": "Welcome to Sensi Store API",
        "docs_url": "/docs",
        "health": "/healthz",
    }

frontend_dist = Path(__file__).resolve().parents[2] / "frontend" / "dist"
if (frontend_dist / "assets").is_dir():
    app.mount("/assets", StaticFiles(directory=frontend_dist / "assets"), name="assets")

@app.get("/{full_path:path}", include_in_schema=False)
def frontend_routes(full_path: str):
    if full_path.startswith("api/"):
        raise HTTPException(status_code=404, detail="API endpoint not found")
    index_file = frontend_dist / "index.html"
    if index_file.is_file():
        return FileResponse(index_file)
    return {"detail": "Frontend build not found"}
