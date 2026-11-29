# PROJECT: Sensi Store (Free Fire Sensitivity Marketplace)

## 1. Overview
Sensi Store is a dedicated digital e-commerce marketplace specializing in device-calibrated Free Fire sensitivity presets, DPI configurations, and gameplay optimization guides for iOS and Android smartphones.

## 2. Core Objectives
- **Device Compatibility Engine**: Three-step Device Finder (OS -> Brand -> Model) matching users with verified tested sensitivity configs.
- **Three-Tier Product Model**: Basic, Pro, and Premium packages with verified sensitivity charts (General, Red Dot, 2X Scope, 4X Scope, Sniper Scope, Free Look, DPI, and Fire Button size).
- **Dual-Market Checkout**: Native INR (₹) with UPI/Razorpay and USD ($) with Stripe.
- **Automated Digital Delivery**: Cryptographically verified post-payment delivery with instant PDF/TXT download tokens and My Orders dashboard access.
- **Administration Suite**: Product management, device database management, order fulfillment, coupon engine, and analytics.

## 3. System Architecture
```
sensi-store/
├── frontend/         # React + TypeScript + Tailwind CSS
├── backend/          # Python + FastAPI + SQLAlchemy + SQLite/PostgreSQL
├── docs/             # PRD, Architecture Specs, Database Schema
├── design-system/    # Black & Red Esports UI/UX Specification (MASTER.md)
└── .planning/        # GSD Roadmap, State, and Phase Plans
```

## 4. Key Constraints & Policies
- **No Unfair Advantage Claims**: The store must never guarantee headshots, rank boosts, or illegal game modifications.
- **Legitimate Digital Assets Only**: Guides, sensitivity values, and setup instructions. No game APKs, mod menus, or third-party hacks.
- **Backend-Verified Payments**: Client success callbacks are strictly untrusted; orders are fulfilled only after cryptographic webhook verification.
