from fastapi import FastAPI, HTTPException, Request, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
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
from sqlalchemy import func
from sqlalchemy.orm import Session
from backend.app.api.v1.devices import router as devices_router
from backend.app.api.v1.products import router as products_router
from backend.app.database.connection import get_db
from backend.app.auth import (
    GoogleAuthError,
    google_user_from_session,
    normalize_customer_email,
    verify_google_id_token,
)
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
    try:
        customer = verify_google_id_token(id_token, GOOGLE_CLIENT_ID)
    except GoogleAuthError as error:
        raise HTTPException(status_code=error.status_code, detail=error.detail) from error
    response = JSONResponse(customer)
    forwarded_protocol = (
        request.headers.get("x-forwarded-proto", "").split(",")[0].strip().lower()
    )
    response.set_cookie(
        "sensi_google_session",
        id_token,
        httponly=True,
        secure=request.url.scheme == "https" or forwarded_protocol == "https",
        samesite="lax",
        max_age=3600,
        path="/",
    )
    return response


@app.post("/api/v1/auth/logout")
def google_logout(request: Request):
    forwarded_protocol = (
        request.headers.get("x-forwarded-proto", "").split(",")[0].strip().lower()
    )
    response = JSONResponse({"signed_out": True})
    response.delete_cookie(
        "sensi_google_session",
        httponly=True,
        secure=request.url.scheme == "https" or forwarded_protocol == "https",
        samesite="lax",
        path="/",
    )
    return response


@app.get("/api/v1/account/orders")
def account_orders(request: Request, db: Session = Depends(get_db)):
    try:
        customer = google_user_from_session(
            request.headers.get("Authorization", ""),
            request.cookies.get("sensi_google_session", ""),
            GOOGLE_CLIENT_ID,
        )
    except GoogleAuthError as error:
        raise HTTPException(status_code=error.status_code, detail=error.detail) from error

    orders = (
        db.query(Order)
        .filter(func.lower(Order.customer_email) == customer["email"].lower())
        .order_by(Order.created_at.desc())
        .all()
    )
    results = []
    for order in orders:
        entitlements = []
        if order.status == "paid":
            for entitlement in order.entitlements:
                if entitlement.is_active != "active":
                    continue
                product_title = db.query(Product.title).filter(
                    Product.id == entitlement.product_id
                ).scalar()
                entitlements.append({
                    "id": entitlement.id,
                    "download_token": entitlement.download_token,
                    "product_title": product_title or "Sensitivity Package",
                })

        results.append({
            "id": order.id,
            "order_number": order.order_number,
            "customer_email": order.customer_email,
            "customer_name": order.customer_name,
            "selected_device": order.selected_device,
            "currency": order.currency,
            "total_amount": order.total_amount,
            "status": order.status,
            "created_at": order.created_at.isoformat() if order.created_at else None,
            "entitlements": entitlements,
        })

    return {
        "profile": {
            "name": customer["name"],
            "email": customer["email"],
            "picture": customer["picture"],
        },
        "orders": results,
    }


@app.get("/api/v1/orders/{order_id}")
def order_payment_status(order_id: str, db: Session = Depends(get_db)):
    order = db.query(Order).filter(
        (Order.id == order_id) | (Order.order_number == order_id)
    ).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return {
        "id": order.id,
        "order_number": order.order_number,
        "status": order.status,
        "created_at": order.created_at.isoformat() if order.created_at else None,
    }


@app.post("/api/v1/orders/initiate")
async def initiate_order(request: Request, db: Session = Depends(get_db)):
    payload = await request.json()
    try:
        customer_email = normalize_customer_email(payload.get("email"))
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error

    product = db.query(Product).filter(
        Product.slug == "complete-free-fire-sensi-bundle",
        Product.is_published == True,
    ).first()
    if not product:
        raise HTTPException(status_code=503, detail="The $100 product is not configured")

    order = Order(
        order_number=f"SENSI-{uuid.uuid4().hex[:10].upper()}",
        customer_email=customer_email,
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
        customer_email=customer_email,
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
