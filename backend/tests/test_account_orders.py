import http.client
import json
import os
import sqlite3
import tempfile
import threading
import unittest
from unittest.mock import patch

from backend.app import auth, server


class AccountOrderApiTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database_path = os.path.join(self.temp_dir.name, "orders.db")
        connection = sqlite3.connect(self.database_path)
        connection.executescript(
            """
            CREATE TABLE orders (
                id TEXT, order_number TEXT, customer_email TEXT, customer_name TEXT,
                selected_device TEXT, currency TEXT, total_amount INTEGER,
                status TEXT, created_at TEXT
            );
            CREATE TABLE entitlements (
                id TEXT, order_id TEXT, product_id TEXT, download_token TEXT,
                is_active TEXT
            );
            CREATE TABLE products (id TEXT, title TEXT);
            INSERT INTO products VALUES ('product-1', 'Sensi Bundle');
            INSERT INTO orders VALUES (
                'paid-1', 'SENSI-PAID1', 'Player@Example.com', 'Player',
                'Pixel 9', 'USD', 10000, 'paid', '2026-01-01T00:00:00'
            );
            INSERT INTO orders VALUES (
                'pending-1', 'SENSI-PEND1', 'player@example.com', 'Player',
                'Pixel 9', 'USD', 10000, 'pending', '2026-01-02T00:00:00'
            );
            INSERT INTO orders VALUES (
                'other-1', 'SENSI-OTHER', 'other@example.com', 'Other',
                'iPhone', 'USD', 10000, 'paid', '2026-01-03T00:00:00'
            );
            INSERT INTO entitlements VALUES (
                'ent-1', 'paid-1', 'product-1', 'tok_paid', 'active'
            );
            INSERT INTO entitlements VALUES (
                'ent-2', 'pending-1', 'product-1', 'tok_pending', 'pending'
            );
            """
        )
        connection.commit()
        connection.close()

        self.database_patch = patch.object(server, "DB_PATH", self.database_path)
        verified_profile = {
            "google_sub": "google-user",
            "email": "player@example.com",
            "name": "Player",
            "picture": None,
        }
        self.auth_patch = patch.object(
            auth, "verify_google_id_token", return_value=verified_profile
        )
        self.verify_patch = patch.object(
            server,
            "verify_google_id_token",
            return_value=verified_profile,
        )
        self.database_patch.start()
        self.auth_patch.start()
        self.verify_patch.start()
        self.httpd = server.ThreadingHTTPServer(("127.0.0.1", 0), server.SensiStoreHandler)
        self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)
        self.thread.start()
        self.addCleanup(self.cleanup_server)

    def cleanup_server(self):
        self.httpd.shutdown()
        self.httpd.server_close()
        self.thread.join(timeout=2)
        self.verify_patch.stop()
        self.auth_patch.stop()
        self.database_patch.stop()
        self.temp_dir.cleanup()

    def get_json(self, path, headers=None):
        connection = http.client.HTTPConnection(*self.httpd.server_address)
        connection.request("GET", path, headers=headers or {})
        response = connection.getresponse()
        data = response.read()
        status = response.status
        connection.close()
        return status, json.loads(data)

    def post_json(self, path, payload):
        connection = http.client.HTTPConnection(*self.httpd.server_address)
        body = json.dumps(payload)
        connection.request(
            "POST",
            path,
            body=body,
            headers={"Content-Type": "application/json"},
        )
        response = connection.getresponse()
        data = response.read()
        status = response.status
        headers = dict(response.getheaders())
        connection.close()
        return status, headers, json.loads(data)

    def test_account_orders_match_verified_email_and_gate_entitlements(self):
        status, response = self.get_json(
            "/api/v1/account/orders",
            headers={"Authorization": "Bearer verified-token"},
        )

        self.assertEqual(status, 200)
        self.assertEqual(response["profile"]["email"], "player@example.com")
        self.assertEqual({order["id"] for order in response["orders"]}, {"paid-1", "pending-1"})
        paid = next(order for order in response["orders"] if order["id"] == "paid-1")
        pending = next(order for order in response["orders"] if order["id"] == "pending-1")
        self.assertEqual(paid["entitlements"][0]["product_title"], "Sensi Bundle")
        self.assertEqual(pending["entitlements"], [])

    def test_account_orders_can_restore_from_session_cookie(self):
        status, response = self.get_json(
            "/api/v1/account/orders",
            headers={"Cookie": "sensi_google_session=verified-token"},
        )

        self.assertEqual(status, 200)
        self.assertEqual(response["profile"]["email"], "player@example.com")

    def test_public_order_status_does_not_expose_customer_or_entitlement_data(self):
        status, response = self.get_json("/api/v1/orders/paid-1")

        self.assertEqual(status, 200)
        self.assertEqual(response["status"], "paid")
        self.assertNotIn("customer_email", response)
        self.assertNotIn("entitlements", response)

    def test_google_sign_in_sets_http_only_session_cookie(self):
        status, headers, profile = self.post_json(
            "/api/v1/auth/google",
            {"id_token": "verified-token"},
        )

        self.assertEqual(status, 200)
        self.assertEqual(profile["email"], "player@example.com")
        self.assertIn("HttpOnly", headers["Set-Cookie"])
        self.assertIn("SameSite=Lax", headers["Set-Cookie"])


if __name__ == "__main__":
    unittest.main()
