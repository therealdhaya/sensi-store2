# Sensi Store - REST API Documentation

## Base URL
- Production: `https://api.sensistore.com/api/v1`
- Local Development: `http://localhost:8000/api/v1`

---

## 1. Devices API

### `GET /devices`
Retrieve list of registered smartphone devices.
- **Query Parameters**:
  - `os`: Filter by `android` or `ios` (optional)
  - `brand`: Filter by brand name (e.g., `Samsung`, `Apple`)
- **Response `200 OK`**:
```json
[
  {
    "id": "dev_12345",
    "brand": "Samsung",
    "model": "Galaxy S24 Ultra",
    "os": "android",
    "screen_hz": 120,
    "generation": "2024 Flagship"
  }
]
```

### `GET /devices/brands`
Retrieve list of unique smartphone brands.
- **Query Parameters**: `os` (`android` or `ios`)
- **Response `200 OK`**:
```json
{
  "brands": ["Apple", "ASUS", "OnePlus", "POCO", "Samsung", "Xiaomi", "iQOO"]
}
```

---

## 2. Products & Sensitivities API

### `GET /products`
Retrieve all published sensitivity packages.
- **Query Parameters**:
  - `tier`: Filter by `basic`, `pro`, or `premium`
  - `device_id`: Filter packages compatible with specific device
  - `search`: Search query string
- **Response `200 OK`**:
```json
[
  {
    "id": "prod_12345",
    "title": "iPhone 15/16 Pro Series - Esports Pro Sensi",
    "slug": "iphone-15-16-pro-esports",
    "description": "Tuned specifically for iOS 120Hz ProMotion touch sampling...",
    "tier": "premium",
    "price_inr": 14900,
    "price_usd": 299,
    "original_price_inr": 29900,
    "sensitivity_config": {
      "general": 98,
      "red_dot": 96,
      "scope_2x": 92,
      "scope_4x": 88,
      "sniper_scope": 55,
      "free_look": 80,
      "dpi": 0,
      "fire_button_size": 42,
      "recommended_graphics": "Ultra",
      "high_fps": "High"
    },
    "version": "v1.0-OB46",
    "rating": "5.0",
    "review_count": 89,
    "supported_devices": ["iPhone 16 Pro Max", "iPhone 16 Pro", "iPhone 15 Pro Max", "iPhone 15 Pro"]
  }
]
```

---

## 3. Orders & Payment Webhooks API

### `POST /orders`
Create an order and initiate payment session.
- **Request Body**:
```json
{
  "email": "gamer@example.com",
  "name": "Alex",
  "device": "Samsung Galaxy S24 Ultra",
  "currency": "INR",
  "items": [
    {
      "product_id": "prod_12345",
      "price": 9900,
      "title": "Samsung Galaxy S Series - Pro Headshot Sensi"
    }
  ]
}
```

### `POST /webhooks/razorpay` (Critical Payment Security)
Razorpay payment confirmation webhook.
- Verifies `X-Razorpay-Signature` using `HMAC-SHA256` secret.
- Idempotently marks order as `PAID`.
- Triggers instant digital entitlement generation.
