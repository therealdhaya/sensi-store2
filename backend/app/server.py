"""
Sensi Store - Multi-Threaded Full-Stack REST API & Web Server with Whop Payments
Uses Python standard library (http.server.ThreadingHTTPServer + sqlite3 + hmac + hashlib)
Supports Whop Embedded Checkout, webhook signature verification (Standard Webhooks / HMAC-SHA256),
and idempotent digital entitlement fulfillment.
"""
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from http.cookies import SimpleCookie, CookieError
import sqlite3
import json
import urllib.parse
import os
import uuid
import base64
import hmac
import hashlib
import time
import mimetypes

if __package__:
    from .auth import (
        GoogleAuthError,
        google_user_from_session,
        normalize_customer_email,
        verify_google_id_token,
    )
else:
    from auth import (
        GoogleAuthError,
        google_user_from_session,
        normalize_customer_email,
        verify_google_id_token,
    )

FRONTEND_DIST_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..", "frontend", "dist")
)
LEGACY_STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")
STATIC_DIR = FRONTEND_DIST_DIR if os.path.isfile(
    os.path.join(FRONTEND_DIST_DIR, "index.html")
) else LEGACY_STATIC_DIR
DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "sensi_store.db"))
GOOGLE_CLIENT_ID = os.environ.get(
    "GOOGLE_CLIENT_ID",
    "519873744652-v50qii36tf9luq5u21ch97tvf4lt03jc.apps.googleusercontent.com",
).strip()
WHOP_PLAN_ID = os.environ.get("WHOP_PLAN_BUNDLE", "plan_ln3B3QRZLyfJf").strip()

# ==============================================================================
# WHOP CONFIGURATION (SERVER-SIDE ONLY - NEVER EXPOSE TO BROWSER)
# Paste your Whop Webhook Signing Secret below or set it as WHOP_WEBHOOK_SECRET env var.
# Do NOT strip the 'ws_' prefix!
# ==============================================================================
WHOP_BIZ_ACCOUNT_ID = "biz_VGWhzRgrcA4avW"
WHOP_BIZ_ACCOUNT_ID = os.environ.get("WHOP_BIZ_ACCOUNT_ID", WHOP_BIZ_ACCOUNT_ID)
WHOP_WEBHOOK_SECRET = os.environ.get("WHOP_WEBHOOK_SECRET", "")


def normalize_catalog():
    if not os.path.isfile(DB_PATH):
        return

    conn = sqlite3.connect(DB_PATH)
    try:
        tables = {
            row[0]
            for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            )
        }
        if not {"products", "devices", "product_devices"}.issubset(tables):
            return

        for table in ("product_devices", "entitlements"):
            if table not in tables:
                continue
            columns = {
                row[1] for row in conn.execute(f"PRAGMA table_info({table})")
            }
            if "updated_at" not in columns:
                conn.execute(f"ALTER TABLE {table} ADD COLUMN updated_at TIMESTAMP")

        keep = conn.execute(
            "SELECT id FROM products "
            "WHERE slug = 'complete-free-fire-sensi-bundle' LIMIT 1"
        ).fetchone()
        if not keep:
            keep = conn.execute(
                "SELECT id FROM products ORDER BY created_at LIMIT 1"
            ).fetchone()
        if not keep:
            return

        product_id = keep[0]
        entitlement_columns = (
            {row[1] for row in conn.execute("PRAGMA table_info(entitlements)")}
            if "entitlements" in tables
            else set()
        )
        order_item_columns = (
            {row[1] for row in conn.execute("PRAGMA table_info(order_items)")}
            if "order_items" in tables
            else set()
        )
        conn.execute(
            "UPDATE products SET title = ?, slug = ?, description = ?, "
            "price_inr = 100000, price_usd = 10000, original_price_inr = NULL "
            "WHERE id = ?",
            (
                "Complete Free Fire Sensi Bundle",
                "complete-free-fire-sensi-bundle",
                "One complete sensitivity bundle for supported iPhone and Android devices.",
                product_id,
            ),
        )
        if "product_id" in entitlement_columns:
            conn.execute(
                "UPDATE entitlements SET product_id = ? WHERE product_id != ?",
                (product_id, product_id),
            )
        if "product_id" in order_item_columns:
            conn.execute(
                "UPDATE order_items SET product_id = ? WHERE product_id != ?",
                (product_id, product_id),
            )
        conn.execute("DELETE FROM product_devices WHERE product_id != ?", (product_id,))
        conn.execute("DELETE FROM products WHERE id != ?", (product_id,))

        product_device_columns = {
            row[1] for row in conn.execute("PRAGMA table_info(product_devices)")
        }
        for (device_id,) in conn.execute("SELECT id FROM devices").fetchall():
            exists = conn.execute(
                "SELECT 1 FROM product_devices "
                "WHERE product_id = ? AND device_id = ?",
                (product_id, device_id),
            ).fetchone()
            if exists:
                continue
            values = {
                "id": str(uuid.uuid4()),
                "product_id": product_id,
                "device_id": device_id,
                "compatibility": "verified",
                "created_at": "CURRENT_TIMESTAMP",
                "updated_at": "CURRENT_TIMESTAMP",
            }
            columns = [column for column in values if column in product_device_columns]
            sql_values = [
                values[column] if column in ("created_at", "updated_at") else "?"
                for column in columns
            ]
            parameters = [
                values[column]
                for column in columns
                if column not in ("created_at", "updated_at")
            ]
            conn.execute(
                f"INSERT INTO product_devices ({', '.join(columns)}) "
                f"VALUES ({', '.join(sql_values)})",
                parameters,
            )
        conn.commit()
    finally:
        conn.close()


def verify_whop_webhook(raw_body: bytes, headers: dict, secret: str) -> bool:
    """
    Verifies Whop webhook signature using Standard Webhooks HMAC-SHA256 specification.
    
    Headers evaluated:
      - webhook-id
      - webhook-timestamp
      - webhook-signature (format: "v1,<base64_sig> ...")
      
    Secret:
      - Literal 'ws_...' string encoded directly to UTF-8 bytes (no base64 decoding of key).
    """
    if not secret or secret == "ws_REPLACE_ME":
        # Secret not yet configured by user
        print("[Whop Webhook] WARNING: WHOP_WEBHOOK_SECRET is set to placeholder 'ws_REPLACE_ME'")
        return False

    norm_headers = {k.lower(): v for k, v in headers.items()}
    msg_id = norm_headers.get("webhook-id")
    timestamp = norm_headers.get("webhook-timestamp")
    signature_header = norm_headers.get("webhook-signature")

    if not (msg_id and timestamp and signature_header):
        print(f"[Whop Webhook] Missing required headers: id={msg_id}, ts={timestamp}, sig={signature_header}")
        return False

    # Prevent replay attacks: ensure timestamp is within 5 minutes (300 seconds)
    try:
        ts_int = int(timestamp)
        now = int(time.time())
        if abs(now - ts_int) > 300:
            print(f"[Whop Webhook] Timestamp delta too large ({abs(now - ts_int)}s)")
            return False
    except ValueError:
        return False

    # 1. Payload to sign: {msg_id}.{timestamp}.{raw_body}
    signed_payload = f"{msg_id}.{timestamp}.".encode("utf-8") + raw_body

    # 2. Compute expected HMAC-SHA256 signature using raw secret bytes (keeping ws_ prefix)
    expected_sig = hmac.new(secret.encode("utf-8"), signed_payload, hashlib.sha256).digest()

    # 3. Signature header may contain multiple space-separated entries like "v1,sig1 v2,sig2"
    for entry in signature_header.split(" "):
        version, _, sig_val = entry.partition(",")
        if version == "v1" and sig_val:
            try:
                decoded_sig = base64.b64decode(sig_val)
                if hmac.compare_digest(decoded_sig, expected_sig):
                    return True
            except Exception as e:
                continue

    print("[Whop Webhook] Signature verification failed against expected HMAC.")
    return False


class SensiStoreHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def _set_headers(self, status=200, content_type="application/json", set_cookie=None):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS, PUT, DELETE")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization, webhook-id, webhook-timestamp, webhook-signature")
        if set_cookie:
            self.send_header("Set-Cookie", set_cookie)
        self.send_header("Connection", "close")
        self.end_headers()

    def do_OPTIONS(self):
        self._set_headers(204)

    def get_db(self):
        conn = sqlite3.connect(DB_PATH, timeout=10.0)
        conn.row_factory = sqlite3.Row
        return conn

    def google_user_or_respond(self):
        session_token = ""
        cookie = SimpleCookie()
        try:
            cookie.load(self.headers.get("Cookie", ""))
        except CookieError:
            pass
        if cookie.get("sensi_google_session"):
            session_token = cookie["sensi_google_session"].value
        try:
            return google_user_from_session(
                self.headers.get("Authorization", ""),
                session_token,
                GOOGLE_CLIENT_ID,
            )
        except GoogleAuthError as error:
            self._set_headers(error.status_code, "application/json")
            self.wfile.write(json.dumps({"error": error.detail}).encode())
            return None

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        query = urllib.parse.parse_qs(parsed.query)

        # Health endpoint
        if path == "/healthz":
            self._set_headers(200, "application/json")
            self.wfile.write(json.dumps({
                "service": "Sensi Store API & Web App",
                "status": "healthy",
                "whop_business": WHOP_BIZ_ACCOUNT_ID,
                "version": "1.1.0"
            }).encode())
            return

        # Favicon
        if path == "/favicon.ico":
            self.send_response(204)
            self.send_header("Connection", "close")
            self.end_headers()
            return

        # API Endpoints
        if path.startswith("/api/v1/"):
            customer = None
            if path == "/api/v1/account/orders":
                customer = self.google_user_or_respond()
                if customer is None:
                    return

            conn = self.get_db()
            cursor = conn.cursor()
            try:
                # Verified Google identities can only read orders for their email.
                if path == "/api/v1/account/orders":
                    orders = cursor.execute(
                        """
                        SELECT id, order_number, customer_email, customer_name,
                               selected_device, currency, total_amount, status, created_at
                        FROM orders
                        WHERE LOWER(customer_email) = LOWER(?)
                        ORDER BY created_at DESC
                        """,
                        (customer["email"],),
                    ).fetchall()
                    results = []
                    for order in orders:
                        item = dict(order)
                        item["entitlements"] = []
                        if item["status"] == "paid":
                            entitlements = cursor.execute(
                                """
                                SELECT e.id, e.download_token, p.title AS product_title
                                FROM entitlements e
                                JOIN products p ON p.id = e.product_id
                                WHERE e.order_id = ? AND e.is_active = 'active'
                                """,
                                (item["id"],),
                            ).fetchall()
                            item["entitlements"] = [
                                dict(entitlement) for entitlement in entitlements
                            ]
                        results.append(item)

                    self._set_headers(200, "application/json")
                    self.wfile.write(json.dumps({
                        "profile": {
                            "name": customer["name"],
                            "email": customer["email"],
                            "picture": customer["picture"],
                        },
                        "orders": results,
                    }).encode())
                    return

                # 1. Devices List
                if path == "/api/v1/devices":
                    sql = "SELECT id, brand, model, os, screen_hz, generation FROM devices WHERE 1=1"
                    params = []
                    if "os" in query:
                        sql += " AND os = ?"
                        params.append(query["os"][0].lower())
                    if "brand" in query:
                        sql += " AND brand LIKE ?"
                        params.append(f"%{query['brand'][0]}%")
                    sql += " ORDER BY brand, model"
                    
                    rows = cursor.execute(sql, params).fetchall()
                    data = [dict(r) for r in rows]
                    self._set_headers(200, "application/json")
                    self.wfile.write(json.dumps(data).encode())
                    return

                # 2. Device Brands
                elif path == "/api/v1/devices/brands":
                    sql = "SELECT DISTINCT brand FROM devices"
                    params = []
                    if "os" in query:
                        sql += " WHERE os = ?"
                        params.append(query["os"][0].lower())
                    sql += " ORDER BY brand"
                    rows = cursor.execute(sql, params).fetchall()
                    brands = [r["brand"] for r in rows]
                    self._set_headers(200, "application/json")
                    self.wfile.write(json.dumps({"brands": brands}).encode())
                    return

                # 3. Products List
                elif path == "/api/v1/products":
                    sql = "SELECT id, title, slug, description, tier, price_inr, price_usd, original_price_inr, sensitivity_config, version, rating, review_count FROM products WHERE is_published = 1"
                    params = []
                    if "tier" in query:
                        sql += " AND tier = ?"
                        params.append(query["tier"][0].lower())
                    if "search" in query:
                        sql += " AND (title LIKE ? OR description LIKE ?)"
                        term = f"%{query['search'][0]}%"
                        params.extend([term, term])
                    sql += " ORDER BY price_inr DESC"

                    rows = cursor.execute(sql, params).fetchall()
                    results = []
                    for r in rows:
                        item = dict(r)
                        item["sensitivity_config"] = json.loads(item["sensitivity_config"])
                        
                        dev_rows = cursor.execute("""
                            SELECT d.model FROM devices d
                            JOIN product_devices pd ON pd.device_id = d.id
                            WHERE pd.product_id = ?
                        """, (item["id"],)).fetchall()
                        item["supported_devices"] = [d["model"] for d in dev_rows]
                        results.append(item)

                    self._set_headers(200, "application/json")
                    self.wfile.write(json.dumps(results).encode())
                    return

                # 4. Product Details
                elif path.startswith("/api/v1/products/"):
                    slug = path.replace("/api/v1/products/", "").strip("/")
                    row = cursor.execute("""
                        SELECT id, title, slug, description, tier, price_inr, price_usd, original_price_inr, sensitivity_config, version, rating, review_count 
                        FROM products WHERE slug = ?
                    """, (slug,)).fetchone()

                    if not row:
                        self._set_headers(404, "application/json")
                        self.wfile.write(json.dumps({"error": "Product not found"}).encode())
                        return

                    item = dict(row)
                    item["sensitivity_config"] = json.loads(item["sensitivity_config"])
                    dev_rows = cursor.execute("""
                        SELECT d.brand, d.model, d.os, d.screen_hz FROM devices d
                        JOIN product_devices pd ON pd.device_id = d.id
                        WHERE pd.product_id = ?
                    """, (item["id"],)).fetchall()
                    item["compatible_devices"] = [dict(d) for d in dev_rows]

                    self._set_headers(200, "application/json")
                    self.wfile.write(json.dumps(item).encode())
                    return

                # 5. Order Lookup (for client verification of server-verified state)
                elif path.startswith("/api/v1/orders/"):
                    order_id = path.replace("/api/v1/orders/", "").strip("/")
                    order_row = cursor.execute(
                        """
                        SELECT id, order_number, status, created_at
                        FROM orders WHERE id = ? OR order_number = ?
                        """,
                        (order_id, order_id),
                    ).fetchone()

                    if not order_row:
                        self._set_headers(404, "application/json")
                        self.wfile.write(json.dumps({"error": "Order not found"}).encode())
                        return

                    res = dict(order_row)
                    self._set_headers(200, "application/json")
                    self.wfile.write(json.dumps(res).encode())
                    return

                else:
                    self._set_headers(404, "application/json")
                    self.wfile.write(json.dumps({"error": "API endpoint not found"}).encode())
                    return
            finally:
                conn.close()

        requested_file = os.path.abspath(
            os.path.join(STATIC_DIR, path.lstrip("/"))
        )
        if (
            os.path.commonpath((STATIC_DIR, requested_file)) == STATIC_DIR
            and os.path.isfile(requested_file)
        ):
            content_type = mimetypes.guess_type(requested_file)[0] or "application/octet-stream"
            self._set_headers(200, content_type)
            with open(requested_file, "rb") as f:
                self.wfile.write(f.read())
            return

        # Serve the React app for the homepage and client-side routes.
        html_file = os.path.join(STATIC_DIR, "index.html")
        if os.path.isfile(html_file):
            self._set_headers(200, "text/html; charset=utf-8")
            with open(html_file, "rb") as f:
                self.wfile.write(f.read())
            return
        else:
            self._set_headers(404, "text/plain")
            self.wfile.write(b"Frontend not found.")

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        length = int(self.headers.get("Content-Length", 0))
        raw_body = self.rfile.read(length) if length > 0 else b""

        try:
            payload = json.loads(raw_body.decode("utf-8")) if raw_body else {}
        except Exception:
            payload = {}

        if path == "/api/v1/auth/google":
            id_token = payload.get("id_token")
            try:
                customer = verify_google_id_token(id_token or "", GOOGLE_CLIENT_ID)
            except GoogleAuthError as error:
                self._set_headers(error.status_code, "application/json")
                self.wfile.write(json.dumps({"error": error.detail}).encode())
                return

            forwarded_protocol = (
                self.headers.get("X-Forwarded-Proto", "")
                .split(",")[0]
                .strip()
                .lower()
            )
            secure_cookie = "; Secure" if forwarded_protocol == "https" else ""
            cookie = (
                f"sensi_google_session={id_token}; HttpOnly; SameSite=Lax; "
                f"Path=/; Max-Age=3600{secure_cookie}"
            )
            self._set_headers(200, "application/json", set_cookie=cookie)
            self.wfile.write(json.dumps(customer).encode())
            return

        elif path == "/api/v1/auth/logout":
            forwarded_protocol = (
                self.headers.get("X-Forwarded-Proto", "")
                .split(",")[0]
                .strip()
                .lower()
            )
            secure_cookie = "; Secure" if forwarded_protocol == "https" else ""
            cookie = (
                "sensi_google_session=; HttpOnly; SameSite=Lax; "
                f"Path=/; Max-Age=0{secure_cookie}"
            )
            self._set_headers(200, "application/json", set_cookie=cookie)
            self.wfile.write(json.dumps({"signed_out": True}).encode())
            return

        # Create a server-priced pending order for the only published bundle.
        elif path == "/api/v1/orders/initiate":
            conn = self.get_db()
            cursor = conn.cursor()
            try:
                product = cursor.execute(
                    "SELECT id FROM products "
                    "WHERE slug = 'complete-free-fire-sensi-bundle' AND is_published = 1"
                ).fetchone()
                if not product:
                    self._set_headers(503, "application/json")
                    self.wfile.write(json.dumps({"error": "The $100 product is not configured"}).encode())
                    return

                try:
                    email = normalize_customer_email(payload.get("email"))
                except ValueError as error:
                    self._set_headers(400, "application/json")
                    self.wfile.write(json.dumps({"error": str(error)}).encode())
                    return
                name = payload.get("name", "Gamer")
                device = payload.get("device", "Universal Device")

                order_id = f"ord_{uuid.uuid4().hex[:12]}"
                order_number = f"SENSI-{uuid.uuid4().hex[:8].upper()}"
                total_amount = 10000

                cursor.execute("""
                    INSERT INTO orders (id, order_number, customer_email, customer_name, selected_device, currency, total_amount, status, payment_provider)
                    VALUES (?, ?, ?, ?, ?, 'USD', ?, 'pending', 'whop')
                """, (order_id, order_number, email, name, device, total_amount))

                cursor.execute("""
                    INSERT INTO entitlements (id, order_id, product_id, customer_email, download_token, downloads_count, max_downloads, is_active)
                    VALUES (?, ?, ?, ?, ?, 0, 10, 'pending_payment')
                """, (
                    str(uuid.uuid4()), order_id, product["id"], email,
                    f"pending_{uuid.uuid4().hex[:8]}",
                ))

                conn.commit()
                self._set_headers(201, "application/json")
                self.wfile.write(json.dumps({
                    "success": True,
                    "order_id": order_id,
                    "order_number": order_number,
                    "status": "pending",
                    "product_code": "bundle",
                    "total_amount": total_amount,
                    "plan_id": WHOP_PLAN_ID,
                }).encode())
                return
            finally:
                conn.close()

        # ======================================================================
        # 2. WHOP WEBHOOK HANDLER (/api/v1/webhooks/whop)
        # Secure, Idempotent, Verified fulfillment of payment.succeeded events
        # ======================================================================
        elif path == "/api/v1/webhooks/whop":
            headers_dict = dict(self.headers)
            
            # Verify signature with raw bytes and secret (keeping ws_ prefix)
            is_valid = verify_whop_webhook(raw_body, headers_dict, WHOP_WEBHOOK_SECRET)
            if not is_valid:
                print("[Whop Webhook] Unauthorized: Invalid or missing webhook signature.")
                self._set_headers(401, "application/json")
                self.wfile.write(json.dumps({"error": "Invalid webhook signature"}).encode())
                return

            event_type = payload.get("type") or payload.get("action")
            data = payload.get("data", {})
            print(f"[Whop Webhook] Received verified event: {event_type}")

            # Whop payment event (e.g. payment.succeeded)
            if event_type in ("payment.succeeded", "payment.updated"):
                # Whop payload may store payment info directly in data or data.payment
                payment_obj = data.get("payment", data)
                payment_status = payment_obj.get("status")
                
                # Check that payment actually succeeded
                if event_type == "payment.succeeded" or payment_status == "succeeded":
                    payment_id = payment_obj.get("id")
                    metadata = payment_obj.get("metadata", {}) or {}
                    
                    # Extract matched order ID passed during checkout
                    order_id = metadata.get("order_id") or metadata.get("orderId")
                    payment_plan_id = (
                        payment_obj.get("variant_id")
                        or payment_obj.get("plan_id")
                        or data.get("variant_id")
                    )

                    if payment_plan_id != WHOP_PLAN_ID:
                        print(f"[Whop Webhook] Payment plan mismatch for order {order_id}; refusing fulfillment.")
                        self._set_headers(200, "application/json")
                        self.wfile.write(json.dumps({"status": "payment_plan_mismatch"}).encode())
                        return

                    if not order_id:
                        print(f"[Whop Webhook] Warning: payment.succeeded without order_id metadata (Payment: {payment_id})")
                        self._set_headers(200, "application/json")
                        self.wfile.write(json.dumps({"status": "acknowledged_no_order_id"}).encode())
                        return

                    conn = self.get_db()
                    cursor = conn.cursor()
                    try:
                        # IDEMPOTENCY CHECK: Is this order already paid?
                        order = cursor.execute("SELECT id, status, order_number, customer_email FROM orders WHERE id = ? OR order_number = ?", (order_id, order_id)).fetchone()
                        
                        if not order:
                            print(f"[Whop Webhook] Order {order_id} not found in database.")
                            self._set_headers(200, "application/json")
                            self.wfile.write(json.dumps({"status": "order_not_found"}).encode())
                            return

                        if order["status"] == "paid":
                            print(f"[Whop Webhook] IDEMPOTENT: Order {order_id} is already paid. Skipping duplicate fulfillment.")
                            self._set_headers(200, "application/json")
                            self.wfile.write(json.dumps({"status": "already_fulfilled"}).encode())
                            return

                        # FULFILL ORDER: Mark as paid and generate secure digital entitlement tokens
                        cursor.execute("""
                            UPDATE orders 
                            SET status = 'paid', payment_provider = 'whop', payment_reference = ?, updated_at = CURRENT_TIMESTAMP
                            WHERE id = ?
                        """, (payment_id, order["id"]))

                        # Activate or generate entitlements
                        existing_ents = cursor.execute("SELECT id FROM entitlements WHERE order_id = ?", (order["id"],)).fetchall()
                        if existing_ents:
                            for ent in existing_ents:
                                new_token = f"tok_whop_{uuid.uuid4().hex}"
                                cursor.execute("""
                                    UPDATE entitlements
                                    SET download_token = ?, is_active = 'active', updated_at = CURRENT_TIMESTAMP
                                    WHERE id = ?
                                """, (new_token, ent["id"]))
                        else:
                            # Generate default entitlement if none pre-allocated
                            new_token = f"tok_whop_{uuid.uuid4().hex}"
                            product = cursor.execute(
                                "SELECT id FROM products "
                                "WHERE slug = 'complete-free-fire-sensi-bundle' LIMIT 1"
                            ).fetchone()
                            if not product:
                                self._set_headers(500, "application/json")
                                self.wfile.write(json.dumps({"error": "Product not found"}).encode())
                                return
                            cursor.execute("""
                                INSERT INTO entitlements (id, order_id, product_id, customer_email, download_token, downloads_count, max_downloads, is_active)
                                VALUES (?, ?, ?, ?, ?, 0, 10, 'active')
                            """, (
                                str(uuid.uuid4()), order["id"], product["id"],
                                order["customer_email"], new_token,
                            ))

                        conn.commit()
                        print(f"[Whop Webhook] SUCCESS: Order {order_id} ({order['order_number']}) marked PAID and entitlements generated. Payment Ref: {payment_id}")
                    finally:
                        conn.close()

            # Always return 200 to acknowledge webhook reception
            self._set_headers(200, "application/json")
            self.wfile.write(json.dumps({"received": True, "event": event_type}).encode())
            return

        else:
            self._set_headers(404, "application/json")
            self.wfile.write(json.dumps({"error": "Endpoint not found"}).encode())


def run_server(port=8000):
    normalize_catalog()
    port = int(os.environ.get("PORT", port))
    server = ThreadingHTTPServer(("0.0.0.0", port), SensiStoreHandler)
    server.daemon_threads = True
    print(f"Sensi Store Whop Payments Server running on http://localhost:{port}")
    print(f"Webhook URL configured at: http://localhost:{port}/api/v1/webhooks/whop")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    server.server_close()


if __name__ == "__main__":
    run_server(8000)
