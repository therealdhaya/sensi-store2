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

### `POST /orders/initiate`
Create a pending, server-priced order and initiate the Whop checkout session.
- **Request Body**:
```json
{
  "email": "gamer@example.com",
  "name": "Alex",
  "device": "Samsung Galaxy S24 Ultra"
}
```

### `POST /webhooks/whop` (Critical Payment Security)
Whop payment confirmation webhook.
- Verifies the Standard Webhooks signature and timestamp.
- Idempotently marks the order as `PAID`.
- Activates digital entitlements only after verified payment.

## 4. Google Sign-In & My Orders

### `POST /auth/google`
Verifies a Google Identity Services ID token. The Google OAuth client ID is public configuration; never put the OAuth client secret in frontend code.
- **Request Body**: `{ "id_token": "<Google ID token>" }`
- **Response `200 OK`**: verified Google profile (`email`, `name`, and `google_sub`).
- Sets a short-lived, `HttpOnly`, `SameSite=Lax` session cookie. The ID token is not saved in browser storage.

### `GET /account/orders`
Returns orders associated with the verified Google account email.
- **Authentication**: Google session cookie (or a verified Google ID token as a bearer token).
- Includes entitlements only for paid orders.
- Orders are displayed in My Orders; product downloads are not emailed.
- Use the same email for checkout and Google sign-in to match an order.

### `GET /orders/{order_id}`
Returns only the payment status and public order reference for checkout status polling. Customer information and entitlements are available only from the authenticated account endpoint.

### `POST /auth/logout`
Clears the Google session cookie.
