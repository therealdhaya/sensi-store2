import uuid
from backend.app.database.connection import SessionLocal, engine, Base
from backend.app.models.device import Device, DeviceOS
from backend.app.models.product import Product, ProductDevice, ProductTier

def seed_database():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    # Check if already seeded
    if db.query(Device).count() > 0:
        print("Database already seeded with devices.")
        db.close()
        return

    print("Seeding Sensi Store database with devices and sensitivity configurations...")

    # 1. Device Catalog
    devices_data = [
        # Apple iOS
        {"brand": "Apple", "model": "iPhone 16 Pro Max", "os": DeviceOS.IOS.value, "screen_hz": 120, "generation": "2024 Flagship"},
        {"brand": "Apple", "model": "iPhone 16 Pro", "os": DeviceOS.IOS.value, "screen_hz": 120, "generation": "2024 Flagship"},
        {"brand": "Apple", "model": "iPhone 15 Pro Max", "os": DeviceOS.IOS.value, "screen_hz": 120, "generation": "2023 Flagship"},
        {"brand": "Apple", "model": "iPhone 15 Pro", "os": DeviceOS.IOS.value, "screen_hz": 120, "generation": "2023 Flagship"},
        {"brand": "Apple", "model": "iPhone 15", "os": DeviceOS.IOS.value, "screen_hz": 60, "generation": "2023 Standard"},
        {"brand": "Apple", "model": "iPhone 14 Pro Max", "os": DeviceOS.IOS.value, "screen_hz": 120, "generation": "2022 Flagship"},
        {"brand": "Apple", "model": "iPhone 14", "os": DeviceOS.IOS.value, "screen_hz": 60, "generation": "2022 Standard"},
        {"brand": "Apple", "model": "iPhone 13", "os": DeviceOS.IOS.value, "screen_hz": 60, "generation": "2021 Standard"},

        # Samsung Android
        {"brand": "Samsung", "model": "Galaxy S24 Ultra", "os": DeviceOS.ANDROID.value, "screen_hz": 120, "generation": "2024 Flagship"},
        {"brand": "Samsung", "model": "Galaxy S24+", "os": DeviceOS.ANDROID.value, "screen_hz": 120, "generation": "2024 Flagship"},
        {"brand": "Samsung", "model": "Galaxy S23 Ultra", "os": DeviceOS.ANDROID.value, "screen_hz": 120, "generation": "2023 Flagship"},
        {"brand": "Samsung", "model": "Galaxy S23 FE", "os": DeviceOS.ANDROID.value, "screen_hz": 120, "generation": "2023 Fan Edition"},
        {"brand": "Samsung", "model": "Galaxy A55 5G", "os": DeviceOS.ANDROID.value, "screen_hz": 120, "generation": "2024 Midrange"},
        {"brand": "Samsung", "model": "Galaxy A35 5G", "os": DeviceOS.ANDROID.value, "screen_hz": 120, "generation": "2024 Midrange"},

        # OnePlus Android
        {"brand": "OnePlus", "model": "OnePlus 12", "os": DeviceOS.ANDROID.value, "screen_hz": 120, "generation": "2024 Flagship"},
        {"brand": "OnePlus", "model": "OnePlus 12R", "os": DeviceOS.ANDROID.value, "screen_hz": 120, "generation": "2024 Performance"},
        {"brand": "OnePlus", "model": "OnePlus 11 5G", "os": DeviceOS.ANDROID.value, "screen_hz": 120, "generation": "2023 Flagship"},
        {"brand": "OnePlus", "model": "Nord CE 4 5G", "os": DeviceOS.ANDROID.value, "screen_hz": 120, "generation": "2024 Budget Speed"},

        # POCO / Xiaomi
        {"brand": "POCO", "model": "POCO X6 Pro 5G", "os": DeviceOS.ANDROID.value, "screen_hz": 120, "generation": "Dimensity 8300 Ultra"},
        {"brand": "POCO", "model": "POCO F6 5G", "os": DeviceOS.ANDROID.value, "screen_hz": 120, "generation": "Snapdragon 8s Gen 3"},
        {"brand": "POCO", "model": "POCO X5 Pro", "os": DeviceOS.ANDROID.value, "screen_hz": 120, "generation": "Midrange Speed"},
        {"brand": "Xiaomi", "model": "Redmi Note 13 Pro+ 5G", "os": DeviceOS.ANDROID.value, "screen_hz": 120, "generation": "2024 Performance"},

        # ASUS ROG & iQOO
        {"brand": "ASUS", "model": "ROG Phone 8 Pro", "os": DeviceOS.ANDROID.value, "screen_hz": 165, "generation": "Ultimate Esports"},
        {"brand": "ASUS", "model": "ROG Phone 7 Ultimate", "os": DeviceOS.ANDROID.value, "screen_hz": 165, "generation": "Esports Beast"},
        {"brand": "iQOO", "model": "iQOO 12 5G", "os": DeviceOS.ANDROID.value, "screen_hz": 144, "generation": "Snapdragon 8 Gen 3"},
        {"brand": "iQOO", "model": "iQOO Neo 9 Pro", "os": DeviceOS.ANDROID.value, "screen_hz": 144, "generation": "Gaming Competitive"}
    ]

    saved_devices = {}
    for d in devices_data:
        dev = Device(**d)
        db.add(dev)
        db.flush()
        saved_devices[f"{dev.brand} {dev.model}"] = dev

    # 2. Sensitivity Products
    products_data = [
        {
            "title": "Complete Free Fire Sensi Bundle",
            "slug": "complete-free-fire-sensi-bundle",
            "description": "One complete sensitivity bundle for supported iPhone and Android devices.",
            "tier": ProductTier.PREMIUM.value,
            "price_inr": 14900,  # ₹149.00
            "price_usd": 10000,  # $100.00
            "original_price_inr": 29900,
            "sensitivity_config": {
                "general": 98,
                "red_dot": 96,
                "scope_2x": 92,
                "scope_4x": 88,
                "sniper_scope": 55,
                "free_look": 80,
                "dpi": 0, # iOS does not use Android DPI
                "fire_button_size": 42,
                "recommended_graphics": "Ultra",
                "high_fps": "High"
            },
            "rating": "5.0",
            "review_count": 89,
            "compatible_models": [
                "Apple iPhone 16 Pro Max", "Apple iPhone 16 Pro", "Apple iPhone 15 Pro Max", "Apple iPhone 15 Pro",
                "Apple iPhone 15", "Apple iPhone 14 Pro Max", "Apple iPhone 14", "Apple iPhone 13",
                "Samsung Galaxy S24 Ultra", "Samsung Galaxy S24+", "Samsung Galaxy S23 Ultra", "Samsung Galaxy S23 FE",
                "Samsung Galaxy A55 5G", "Samsung Galaxy A35 5G",
                "OnePlus OnePlus 12", "OnePlus OnePlus 12R", "OnePlus OnePlus 11 5G", "OnePlus Nord CE 4 5G",
                "POCO POCO X6 Pro 5G", "POCO POCO F6 5G", "POCO POCO X5 Pro", "Xiaomi Redmi Note 13 Pro+ 5G",
                "ASUS ROG Phone 8 Pro", "ASUS ROG Phone 7 Ultimate", "iQOO iQOO 12 5G", "iQOO iQOO Neo 9 Pro"
            ]
        },
        {
            "title": "Samsung Galaxy S Series - Pro Headshot Sensi",
            "slug": "samsung-s23-s24-pro-sensi",
            "description": "Engineered for Dynamic AMOLED 2X 120Hz displays. Calibrated with custom DPI and touch sensitivity multipliers.",
            "tier": ProductTier.PRO.value,
            "price_inr": 9900,   # ₹99.00
            "price_usd": 10000,  # $100.00
            "original_price_inr": 19900,
            "sensitivity_config": {
                "general": 96,
                "red_dot": 94,
                "scope_2x": 89,
                "scope_4x": 85,
                "sniper_scope": 52,
                "free_look": 75,
                "dpi": 440,
                "fire_button_size": 48,
                "recommended_graphics": "Standard",
                "high_fps": "High"
            },
            "rating": "4.9",
            "review_count": 64,
            "compatible_models": ["Samsung Galaxy S24 Ultra", "Samsung Galaxy S24+", "Samsung Galaxy S23 Ultra", "Samsung Galaxy S23 FE"]
        },
        {
            "title": "OnePlus High Refresh Sensi Pack",
            "slug": "oneplus-11-12-high-refresh-sensi",
            "description": "Optimized for OxygenOS HyperBoost touch sampling engine. Fast scope acquisition and reliable recoil recovery.",
            "tier": ProductTier.PRO.value,
            "price_inr": 9900,
            "price_usd": 10000,
            "original_price_inr": 18900,
            "sensitivity_config": {
                "general": 95,
                "red_dot": 92,
                "scope_2x": 88,
                "scope_4x": 84,
                "sniper_scope": 50,
                "free_look": 78,
                "dpi": 420,
                "fire_button_size": 45,
                "recommended_graphics": "Smooth",
                "high_fps": "High"
            },
            "rating": "4.8",
            "review_count": 42,
            "compatible_models": ["OnePlus OnePlus 12", "OnePlus OnePlus 12R", "OnePlus OnePlus 11 5G"]
        },
        {
            "title": "POCO & Xiaomi Speed Sensi Guide",
            "slug": "poco-xiaomi-speed-sensi",
            "description": "High-performance configuration for POCO and Redmi Note series. Combines custom DPI with tuned drag sensitivity.",
            "tier": ProductTier.BASIC.value,
            "price_inr": 4900,   # ₹49.00
            "price_usd": 10000,  # $100.00
            "original_price_inr": 9900,
            "sensitivity_config": {
                "general": 94,
                "red_dot": 90,
                "scope_2x": 85,
                "scope_4x": 80,
                "sniper_scope": 48,
                "free_look": 70,
                "dpi": 392,
                "fire_button_size": 52,
                "recommended_graphics": "Smooth",
                "high_fps": "High"
            },
            "rating": "4.7",
            "review_count": 56,
            "compatible_models": ["POCO POCO X6 Pro 5G", "POCO POCO F6 5G", "POCO POCO X5 Pro", "Xiaomi Redmi Note 13 Pro+ 5G"]
        },
        {
            "title": "ASUS ROG & iQOO Ultra Tournament Pack",
            "slug": "rog-iqoo-ultra-tournament-pack",
            "description": "Extreme competitive preset designed for 144Hz & 165Hz screen refresh rates. Max responsive flick calibration.",
            "tier": ProductTier.PREMIUM.value,
            "price_inr": 19900,  # ₹199.00
            "price_usd": 10000,  # $100.00
            "original_price_inr": 39900,
            "sensitivity_config": {
                "general": 100,
                "red_dot": 98,
                "scope_2x": 95,
                "scope_4x": 92,
                "sniper_scope": 60,
                "free_look": 88,
                "dpi": 480,
                "fire_button_size": 40,
                "recommended_graphics": "Standard",
                "high_fps": "High"
            },
            "rating": "5.0",
            "review_count": 112,
            "compatible_models": ["ASUS ROG Phone 8 Pro", "ASUS ROG Phone 7 Ultimate", "iQOO iQOO 12 5G", "iQOO iQOO Neo 9 Pro"]
        }
    ]

    products_data = products_data[:1]
    for p in products_data:
        comp_models = p.pop("compatible_models", [])
        prod = Product(**p)
        db.add(prod)
        db.flush()

        for model_key in comp_models:
            dev = saved_devices.get(model_key)
            if dev:
                link = ProductDevice(product_id=prod.id, device_id=dev.id, compatibility="verified")
                db.add(link)

    db.commit()
    print("Database seeding completed successfully!")
    db.close()

if __name__ == "__main__":
    seed_database()
