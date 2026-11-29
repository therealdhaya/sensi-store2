import sqlite3
import json
import uuid
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "sensi_store.db")

def init_and_seed_db():
    print(f"Connecting to database at {DB_PATH}...")
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # 1. Create Tables
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS devices (
        id TEXT PRIMARY KEY,
        brand TEXT NOT NULL,
        model TEXT NOT NULL,
        os TEXT NOT NULL,
        screen_hz INTEGER DEFAULT 60,
        generation TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS products (
        id TEXT PRIMARY KEY,
        title TEXT NOT NULL,
        slug TEXT UNIQUE NOT NULL,
        description TEXT NOT NULL,
        tier TEXT DEFAULT 'pro',
        price_inr INTEGER NOT NULL,
        price_usd INTEGER NOT NULL,
        original_price_inr INTEGER,
        sensitivity_config TEXT NOT NULL,
        version TEXT DEFAULT 'v1.0-OB46',
        is_published BOOLEAN DEFAULT 1,
        rating TEXT DEFAULT '4.9',
        review_count INTEGER DEFAULT 24,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS product_devices (
        id TEXT PRIMARY KEY,
        product_id TEXT NOT NULL,
        device_id TEXT NOT NULL,
        compatibility TEXT DEFAULT 'verified',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (product_id) REFERENCES products(id),
        FOREIGN KEY (device_id) REFERENCES devices(id)
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS orders (
        id TEXT PRIMARY KEY,
        order_number TEXT UNIQUE NOT NULL,
        customer_email TEXT NOT NULL,
        customer_name TEXT,
        selected_device TEXT,
        currency TEXT DEFAULT 'INR',
        total_amount INTEGER NOT NULL,
        status TEXT DEFAULT 'pending',
        payment_provider TEXT,
        payment_reference TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS entitlements (
        id TEXT PRIMARY KEY,
        order_id TEXT NOT NULL,
        product_id TEXT NOT NULL,
        customer_email TEXT NOT NULL,
        download_token TEXT UNIQUE NOT NULL,
        downloads_count INTEGER DEFAULT 0,
        max_downloads INTEGER DEFAULT 10,
        is_active TEXT DEFAULT 'active',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (order_id) REFERENCES orders(id),
        FOREIGN KEY (product_id) REFERENCES products(id)
    );
    """)

    # Check if devices already exist
    cursor.execute("SELECT COUNT(*) FROM devices")
    count = cursor.fetchone()[0]
    if count > 0:
        print(f"Database already contains {count} devices.")
        conn.close()
        return

    print("Inserting Free Fire device specifications and sensitivity packages...")

    devices = [
        # iOS
        (str(uuid.uuid4()), "Apple", "iPhone 16 Pro Max", "ios", 120, "2024 Flagship"),
        (str(uuid.uuid4()), "Apple", "iPhone 16 Pro", "ios", 120, "2024 Flagship"),
        (str(uuid.uuid4()), "Apple", "iPhone 15 Pro Max", "ios", 120, "2023 Flagship"),
        (str(uuid.uuid4()), "Apple", "iPhone 15 Pro", "ios", 120, "2023 Flagship"),
        (str(uuid.uuid4()), "Apple", "iPhone 15", "ios", 60, "2023 Standard"),
        (str(uuid.uuid4()), "Apple", "iPhone 14 Pro Max", "ios", 120, "2022 Flagship"),
        (str(uuid.uuid4()), "Apple", "iPhone 14", "ios", 60, "2022 Standard"),
        (str(uuid.uuid4()), "Apple", "iPhone 13", "ios", 60, "2021 Standard"),

        # Samsung
        (str(uuid.uuid4()), "Samsung", "Galaxy S24 Ultra", "android", 120, "2024 Flagship"),
        (str(uuid.uuid4()), "Samsung", "Galaxy S24+", "android", 120, "2024 Flagship"),
        (str(uuid.uuid4()), "Samsung", "Galaxy S23 Ultra", "android", 120, "2023 Flagship"),
        (str(uuid.uuid4()), "Samsung", "Galaxy S23 FE", "android", 120, "2023 Fan Edition"),
        (str(uuid.uuid4()), "Samsung", "Galaxy A55 5G", "android", 120, "2024 Midrange"),
        (str(uuid.uuid4()), "Samsung", "Galaxy A35 5G", "android", 120, "2024 Midrange"),

        # OnePlus
        (str(uuid.uuid4()), "OnePlus", "OnePlus 12", "android", 120, "2024 Flagship"),
        (str(uuid.uuid4()), "OnePlus", "OnePlus 12R", "android", 120, "2024 Performance"),
        (str(uuid.uuid4()), "OnePlus", "OnePlus 11 5G", "android", 120, "2023 Flagship"),
        (str(uuid.uuid4()), "OnePlus", "Nord CE 4 5G", "android", 120, "2024 Budget Speed"),

        # POCO & Xiaomi
        (str(uuid.uuid4()), "POCO", "POCO X6 Pro 5G", "android", 120, "Dimensity 8300 Ultra"),
        (str(uuid.uuid4()), "POCO", "POCO F6 5G", "android", 120, "Snapdragon 8s Gen 3"),
        (str(uuid.uuid4()), "POCO", "POCO X5 Pro", "android", 120, "Midrange Speed"),
        (str(uuid.uuid4()), "Xiaomi", "Redmi Note 13 Pro+ 5G", "android", 120, "2024 Performance"),

        # ASUS ROG & iQOO
        (str(uuid.uuid4()), "ASUS", "ROG Phone 8 Pro", "android", 165, "Ultimate Esports"),
        (str(uuid.uuid4()), "ASUS", "ROG Phone 7 Ultimate", "android", 165, "Esports Beast"),
        (str(uuid.uuid4()), "iQOO", "iQOO 12 5G", "android", 144, "Snapdragon 8 Gen 3"),
        (str(uuid.uuid4()), "iQOO", "iQOO Neo 9 Pro", "android", 144, "Gaming Competitive")
    ]

    products = products[:1]
    cursor.executemany("""
    INSERT INTO devices (id, brand, model, os, screen_hz, generation)
    VALUES (?, ?, ?, ?, ?, ?);
    """, devices)

    # Products
    products = [
        (
            str(uuid.uuid4()),
            "Complete Free Fire Sensi Bundle",
            "complete-free-fire-sensi-bundle",
            "One complete sensitivity bundle for supported iPhone and Android devices.",
            "premium",
            14900, 10000, 29900,
            json.dumps({
                "general": 98, "red_dot": 96, "scope_2x": 92, "scope_4x": 88,
                "sniper_scope": 55, "free_look": 80, "dpi": 0, "fire_button_size": 42,
                "recommended_graphics": "Ultra", "high_fps": "High"
            }),
            "v1.0-OB46", 1, "5.0", 89
        ),
        (
            str(uuid.uuid4()),
            "Samsung Galaxy S Series - Pro Headshot Sensi",
            "samsung-s23-s24-pro-sensi",
            "Engineered for Dynamic AMOLED 2X 120Hz displays. Calibrated with custom DPI and touch sensitivity multipliers.",
            "pro",
            9900, 10000, 19900,
            json.dumps({
                "general": 96, "red_dot": 94, "scope_2x": 89, "scope_4x": 85,
                "sniper_scope": 52, "free_look": 75, "dpi": 440, "fire_button_size": 48,
                "recommended_graphics": "Standard", "high_fps": "High"
            }),
            "v1.0-OB46", 1, "4.9", 64
        ),
        (
            str(uuid.uuid4()),
            "OnePlus High Refresh Sensi Pack",
            "oneplus-11-12-high-refresh-sensi",
            "Optimized for OxygenOS HyperBoost touch sampling engine. Fast scope acquisition and reliable recoil recovery.",
            "pro",
            9900, 10000, 18900,
            json.dumps({
                "general": 95, "red_dot": 92, "scope_2x": 88, "scope_4x": 84,
                "sniper_scope": 50, "free_look": 78, "dpi": 420, "fire_button_size": 45,
                "recommended_graphics": "Smooth", "high_fps": "High"
            }),
            "v1.0-OB46", 1, "4.8", 42
        ),
        (
            str(uuid.uuid4()),
            "POCO & Xiaomi Speed Sensi Guide",
            "poco-xiaomi-speed-sensi",
            "High-performance configuration for POCO and Redmi Note series. Combines custom DPI with tuned drag sensitivity.",
            "basic",
            4900, 10000, 9900,
            json.dumps({
                "general": 94, "red_dot": 90, "scope_2x": 85, "scope_4x": 80,
                "sniper_scope": 48, "free_look": 70, "dpi": 392, "fire_button_size": 52,
                "recommended_graphics": "Smooth", "high_fps": "High"
            }),
            "v1.0-OB46", 1, "4.7", 56
        ),
        (
            str(uuid.uuid4()),
            "ASUS ROG & iQOO Ultra Tournament Pack",
            "rog-iqoo-ultra-tournament-pack",
            "Extreme competitive preset designed for 144Hz & 165Hz screen refresh rates. Max responsive flick calibration.",
            "premium",
            19900, 10000, 39900,
            json.dumps({
                "general": 100, "red_dot": 98, "scope_2x": 95, "scope_4x": 92,
                "sniper_scope": 60, "free_look": 88, "dpi": 480, "fire_button_size": 40,
                "recommended_graphics": "Standard", "high_fps": "High"
            }),
            "v1.0-OB46", 1, "5.0", 112
        )
    ]

    cursor.executemany("""
    INSERT INTO products (id, title, slug, description, tier, price_inr, price_usd, original_price_inr, sensitivity_config, version, is_published, rating, review_count)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
    """, products)

    # Link product-devices
    for prod in products:
        prod_id = prod[0]
        prod_slug = prod[2]
        
        if "iphone" in prod_slug:
            cursor.execute("SELECT id FROM devices WHERE os = 'ios'")
        elif "samsung" in prod_slug:
            cursor.execute("SELECT id FROM devices WHERE brand = 'Samsung'")
        elif "oneplus" in prod_slug:
            cursor.execute("SELECT id FROM devices WHERE brand = 'OnePlus'")
        elif "poco" in prod_slug:
            cursor.execute("SELECT id FROM devices WHERE brand IN ('POCO', 'Xiaomi')")
        elif "rog" in prod_slug:
            cursor.execute("SELECT id FROM devices WHERE brand IN ('ASUS', 'iQOO')")
        else:
            cursor.execute("SELECT id FROM devices LIMIT 5")
            
        matching_dev_ids = cursor.fetchall()
        links = [(str(uuid.uuid4()), prod_id, dev_id[0], 'verified') for dev_id in matching_dev_ids]
        cursor.executemany("""
        INSERT INTO product_devices (id, product_id, device_id, compatibility)
        VALUES (?, ?, ?, ?);
        """, links)

    conn.commit()
    conn.close()
    print("Database initialization and seed complete!")

if __name__ == "__main__":
    init_and_seed_db()
