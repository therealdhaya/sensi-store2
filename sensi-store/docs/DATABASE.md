# Sensi Store - Database Specification (`DATABASE.md`)

## 1. Storage Overview
- **Development**: SQLite (`backend/sensi_store.db`)
- **Production**: PostgreSQL 15+
- **Price Representation**: Prices stored as integer minor units (paise in INR, cents in USD) to eliminate IEEE floating-point arithmetic errors.

---

## 2. Relational Schema & Entity Relationship

```
+---------------+         +-------------------+         +-----------------+
|    devices    | <-----> |  product_devices  | <-----> |    products     |
+---------------+         +-------------------+         +-----------------+
| id (PK)       |         | id (PK)           |         | id (PK)         |
| brand         |         | product_id (FK)   |         | title           |
| model         |         | device_id (FK)    |         | slug (UNIQUE)   |
| os            |         | compatibility     |         | tier            |
| screen_hz     |         +-------------------+         | price_inr       |
| generation    |                                       | price_usd       |
+---------------+                                       | sensitivity_cfg |
                                                        +-----------------+
                                                                 ^
                                                                 |
                                                                 v
+---------------+         +-------------------+         +-----------------+
|     users     | ------> |      orders       | ------> |  entitlements   |
+---------------+         +-------------------+         +-----------------+
| id (PK)       |         | id (PK)           |         | id (PK)         |
| email (UNIQUE)|         | order_number(UNQ) |         | order_id (FK)   |
| password_hash |         | customer_email    |         | product_id (FK) |
| role          |         | currency          |         | download_token  |
+---------------+         | total_amount      |         | downloads_count |
                          | status (PAID/etc) |         | is_active       |
                          +-------------------+         +-----------------+
```

---

## 3. Database Constraints & Security
1. **Unique Indices**: `products.slug`, `orders.order_number`, `entitlements.download_token`.
2. **Foreign Key Cascades**: Deleting an order cascades to its items and entitlements.
3. **Idempotency**: Webhook payment processing checks if transaction ID exists before marking paid.
4. **Token Expiry**: Digital download tokens enforce a maximum download count (default: 10).
