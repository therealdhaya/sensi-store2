# Phase 1: Technical & Architecture Research

## 1. Domain & Architecture Analysis
Sensi Store requires a high-performance, responsive e-commerce web application with:
1. **Device Hierarchy**: OS (Android/iOS) -> Brand (Apple, Samsung, etc.) -> Model (iPhone 15 Pro, S24 Ultra, etc.) -> Sensitivity Configurations.
2. **Product Bundling**: Sensitivity packages belong to categories (Basic, Pro, Premium) with device compatibility mappings.
3. **Data Integrity & Storage**:
   - Currency minor units: Store in integer paise (₹) or cents ($) with currency field.
   - Dual currency support: Live currency conversion factor or configurable pricing table.
   - Sensitivity data structure: Structured JSON containing:
     - `general`: 0 - 100
     - `red_dot`: 0 - 100
     - `scope_2x`: 0 - 100
     - `scope_4x`: 0 - 100
     - `sniper_scope`: 0 - 100
     - `free_look`: 0 - 100
     - `dpi`: integer (e.g., 360, 440, 480, 520, 600)
     - `fire_button_size`: percentage (e.g., 42%, 48%, 54%)
     - `recommended_graphics`: Smooth / Standard / Ultra
     - `high_fps`: Normal / High

## 2. Backend Stack & Patterns
- **Framework**: FastAPI with async SQLAlchemy 2.0.
- **Database**: SQLite (local development / test) and PostgreSQL compatible.
- **Data Models**:
  - `User`: Accounts, role (customer, admin, product_manager).
  - `Device`: Brand, model, OS, screen refresh rate, release year.
  - `Category`: Basic, Pro, Premium.
  - `Product`: Title, slug, description, price_inr, price_usd, tier, sensitivity specs.
  - `ProductDevice`: Many-to-many link with compatibility status (`tested`, `verified`, `experimental`).
  - `Order` & `OrderItem`: Order tracking, total, currency, status.
  - `Payment`: Transaction reference, provider, status.
  - `Entitlement`: Generated digital entitlement linked to verified paid order.

## 3. Frontend Architecture
- **Framework**: React 18 + TypeScript with Tailwind CSS.
- **Design Tokens**: Configured directly in Tailwind theme (`tailwind.config.js`) matching `design-system/sensi-store/MASTER.md`.
- **State Management**:
  - `CartContext`: Local storage synced cart state.
  - `DeviceContext`: Current active device selection filter.
  - `CurrencyContext`: Active display currency toggle (INR / USD).
