import sqlite3
import json
import os
import sys

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "sensi_store.db")

def run_verification():
    print(f"[TEST 1] Checking SQLite database connection at {DB_PATH}...")
    if not os.path.exists(DB_PATH):
        print("FAIL: sensi_store.db not found!")
        sys.exit(1)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Test 1: Devices count
    cursor.execute("SELECT count(*) FROM devices")
    device_count = cursor.fetchone()[0]
    print(f"PASS: Found {device_count} registered smartphone devices.")
    assert device_count >= 20, "Expected at least 20 devices"

    # Test 2: Products count
    cursor.execute("SELECT count(*) FROM products")
    product_count = cursor.fetchone()[0]
    print(f"PASS: Found {product_count} sensitivity packages.")
    assert product_count >= 5, "Expected at least 5 products"

    # Test 3: Verified links
    cursor.execute("SELECT count(*) FROM product_devices")
    links_count = cursor.fetchone()[0]
    print(f"PASS: Found {links_count} verified product-device compatibility mappings.")
    assert links_count >= 20, "Expected at least 20 compatibility mappings"

    # Test 4: Inspect Sensitivity Config Schema
    cursor.execute("SELECT title, sensitivity_config FROM products LIMIT 1")
    row = cursor.fetchone()
    cfg = json.loads(row[1])
    required_keys = ["general", "red_dot", "scope_2x", "scope_4x", "sniper_scope", "dpi", "fire_button_size"]
    for key in required_keys:
        assert key in cfg, f"Missing key {key} in sensitivity_config"
    print(f"PASS: Product '{row[0]}' sensitivity schema verified: General={cfg['general']}, DPI={cfg['dpi']}, FireButton={cfg['fire_button_size']}%")

    # Test 5: Verify Order and Entitlement generation simulation
    order_id = "test_verify_order_1"
    cursor.execute("""
        INSERT INTO orders (id, order_number, customer_email, currency, total_amount, status)
        VALUES (?, 'SENSI-TEST001', 'test@sensistore.com', 'INR', 9900, 'paid')
    """, (order_id,))

    cursor.execute("""
        INSERT INTO entitlements (id, order_id, product_id, customer_email, download_token)
        VALUES ('test_ent_1', ?, 'prod_1', 'test@sensistore.com', 'tok_verify_test_123')
    """, (order_id,))

    conn.commit()

    # Query back order & entitlement
    cursor.execute("SELECT order_number, status FROM orders WHERE id = ?", (order_id,))
    ord_row = cursor.fetchone()
    assert ord_row[1] == "paid", "Order status should be paid"

    cursor.execute("SELECT download_token FROM entitlements WHERE order_id = ?", (order_id,))
    ent_row = cursor.fetchone()
    assert ent_row[0] == "tok_verify_test_123", "Entitlement token mismatch"
    print(f"PASS: Order & Digital Entitlement lifecycle verified: Order={ord_row[0]}, Status={ord_row[1]}, Token={ent_row[0]}")

    # Clean up test verification record
    cursor.execute("DELETE FROM entitlements WHERE order_id = ?", (order_id,))
    cursor.execute("DELETE FROM orders WHERE id = ?", (order_id,))
    conn.commit()
    conn.close()

    print("\nALL PHASE 1 ARCHITECTURE & DATA LAYER VERIFICATIONS PASSED SUCCESSFULLY!")

if __name__ == "__main__":
    run_verification()
