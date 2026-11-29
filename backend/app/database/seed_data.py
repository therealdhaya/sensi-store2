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
    products_data = [{
        "title": "Complete Free Fire Sensi Bundle",
        "slug": "complete-free-fire-sensi-bundle",
        "description": "One complete sensitivity bundle for supported iPhone and Android devices.",
        "tier": ProductTier.PREMIUM.value,
        "price_inr": 100000,
        "price_usd": 10000,
        "original_price_inr": None,
        "sensitivity_config": {
            "general": 185,
            "red_dot": 185,
            "scope_2x": 185,
            "scope_4x": 170,
            "sniper_scope": 150,
            "free_look": 150,
            "dpi": 440,
            "fire_button_size": 48,
            "recommended_graphics": "Smooth",
            "high_fps": "High",
        },
        "rating": "5.0",
        "review_count": 112,
        "compatible_models": [
            "Apple iPhone 16 Pro Max", "Apple iPhone 16 Pro", "Apple iPhone 15 Pro Max", "Apple iPhone 15 Pro",
            "Apple iPhone 15", "Apple iPhone 14 Pro Max", "Apple iPhone 14", "Apple iPhone 13",
            "Samsung Galaxy S24 Ultra", "Samsung Galaxy S24+", "Samsung Galaxy S23 Ultra", "Samsung Galaxy S23 FE",
            "Samsung Galaxy A55 5G", "Samsung Galaxy A35 5G",
            "OnePlus OnePlus 12", "OnePlus OnePlus 12R", "OnePlus OnePlus 11 5G", "OnePlus Nord CE 4 5G",
            "POCO POCO X6 Pro 5G", "POCO POCO F6 5G", "POCO POCO X5 Pro", "Xiaomi Redmi Note 13 Pro+ 5G",
            "ASUS ROG Phone 8 Pro", "ASUS ROG Phone 7 Ultimate", "iQOO iQOO 12 5G", "iQOO iQOO Neo 9 Pro",
        ],
    }]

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
