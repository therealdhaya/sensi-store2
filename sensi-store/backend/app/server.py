"""
Sensi Store - Multi-Threaded Full-Stack REST API & Web Server with Whop Payments
Uses Python standard library (http.server.ThreadingHTTPServer + sqlite3 + hmac + hashlib)
Supports Whop Embedded Checkout, webhook signature verification (Standard Webhooks / HMAC-SHA256),
and idempotent digital entitlement fulfillment.
"""
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
import sqlite3
import json
import urllib.parse
import os
import uuid
import base64
import hmac
import hashlib
import time

STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")
DB_PATH = os.path.join(os.path.dirname(__file__), "..", "sensi_store.db")

# ==============================================================================
# WHOP CONFIGURATION (SERVER-SIDE ONLY - NEVER EXPOSE TO BROWSER)
# Paste your Whop Webhook Signing Secret below or set it as WHOP_WEBHOOK_SECRET env var.
# Do NOT strip the 'ws_' prefix!
# ==============================================================================
WHOP_BIZ_ACCOUNT_ID = "biz_VGWhzRgrcA4avW"
WHOP_WEBHOOK_SECRET = os.environ.get("WHOP_WEBHOOK_SECRET", "ws_REPLACE_ME")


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

    def _set_headers(self, status=200, content_type="application/json"):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS, PUT, DELETE")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization, webhook-id, webhook-timestamp, webhook-signature")
        self.send_header("Connection", "close")
        self.end_headers()

    def do_OPTIONS(self):
        self._set_headers(204)

    def get_db(self):
        conn = sqlite3.connect(DB_PATH, timeout=10.0)
        conn.row_factory = sqlite3.Row
        return conn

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
            conn = self.get_db()
            cursor = conn.cursor()
            try:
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
                        "SELECT id, order_number, customer_email, customer_name, selected_device, currency, total_amount, status, payment_provider, payment_reference, created_at FROM orders WHERE id = ? OR order_number = ?", 
                        (order_id, order_id)
                    ).fetchone()

                    if not order_row:
                        self._set_headers(404, "application/json")
                        self.wfile.write(json.dumps({"error": "Order not found"}).encode())
                        return

                    res = dict(order_row)
                    # Include digital entitlements ONLY if status is 'paid' (Security Guardrail)
                    if res["status"] == "paid":
                        ent_rows = cursor.execute(
                            "SELECT id, product_id, download_token, downloads_count, max_downloads, is_active FROM entitlements WHERE order_id = ?", 
                            (res["id"],)
                        ).fetchall()
                        res["entitlements"] = [dict(e) for e in ent_rows]
                    else:
                        res["entitlements"] = []

                    self._set_headers(200, "application/json")
                    self.wfile.write(json.dumps(res).encode())
                    return

                else:
                    self._set_headers(404, "application/json")
                    self.wfile.write(json.dumps({"error": "API endpoint not found"}).encode())
                    return
            finally:
                conn.close()

        # Serve Frontend Web App (HTML) for all other paths (including /checkout/return)
        html_file = os.path.join(STATIC_DIR, "index.html")
        if os.path.exists(html_file):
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

        # ======================================================================
        # 1. INITIATE ORDER (Frontend calls this before mounting Whop Checkout)
        # Creates a pending order and returns the server-generated order_id for metadata
        # ======================================================================
        if path == "/api/v1/orders/initiate":
            conn = self.get_db()
            cursor = conn.cursor()
            try:
                email = payload.get("email", "customer@sensistore.com")
                name = payload.get("name", "Gamer")
                device = payload.get("device", "Universal Device")
                currency = payload.get("currency", "USD")
                items = payload.get("items", [])

                order_id = f"ord_{uuid.uuid4().hex[:12]}"
                order_number = f"SENSI-{uuid.uuid4().hex[:8].upper()}"

                # Total amount in minor units (default or from plan)
                total_amount = sum(it.get("price", 0) for it in items)

                cursor.execute("""
                    INSERT INTO orders (id, order_number, customer_email, customer_name, selected_device, currency, total_amount, status, payment_provider)
                    VALUES (?, ?, ?, ?, ?, ?, ?, 'pending', 'whop')
                """, (order_id, order_number, email, name, device, currency, total_amount))

                # Record pending item associations
                for it in items:
                    prod_id = it.get("id") or it.get("product_id")
                    if prod_id:
                        cursor.execute("""
                            INSERT INTO entitlements (id, order_id, product_id, customer_email, download_token, downloads_count, max_downloads, is_active)
                            VALUES (?, ?, ?, ?, ?, 0, 10, 'pending_payment')
                        """, (str(uuid.uuid4()), order_id, prod_id, email, f"pending_{uuid.uuid4().hex[:8]}"))

                conn.commit()
                self._set_headers(201, "application/json")
                self.wfile.write(json.dumps({
                    "success": True,
                    "order_id": order_id,
                    "order_number": order_number,
                    "status": "pending"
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
                            cursor.execute("""
                                INSERT INTO entitlements (id, order_id, product_id, customer_email, download_token, downloads_count, max_downloads, is_active)
                                VALUES (?, ?, 'prod_1', ?, ?, 0, 10, 'active')
                            """, (str(uuid.uuid4()), order["id"], order["customer_email"], new_token))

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
