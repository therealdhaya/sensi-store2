# Sensi Store - Master Product Requirements Document (PRD)

> **Version:** 1.0  
> **Status:** Finalized Master Specification  
> **Product Type:** Digital E-Commerce Marketplace  
> **Target Market:** Global (Primary: INR ₹, Secondary: USD $)  
> **Design Theme:** Black & Red Esports  

---

## 1. Executive Summary & Vision
Sensi Store is a digital marketplace dedicated to device-specific Free Fire sensitivity configurations, gameplay optimization guides, and premium sensitivity packages. 

The platform enables mobile gamers to:
1. Select their exact mobile device model (Android & iOS).
2. Compare Basic, Pro, and Premium sensitivity configurations.
3. Securely purchase digital products (UPI, Cards, NetBanking, International Stripe/PayPal).
4. Receive instant automated digital delivery via encrypted time-limited download links and customer dashboard.
5. Access past orders and download updates anytime.

---

## 2. Target Audience
- **Competitive Players**: Seeking precise DPI, touch response, and scope sensitivity benchmarks.
- **Headshot-Focused Players**: Looking for drag-headshot configurations calibrated for their screen refresh rate (60Hz, 90Hz, 120Hz, 144Hz).
- **Casual & Beginner Players**: Affordable sensitivity presets and starter packages.
- **Device-Specific Audiences**: Filtered by Brand (Apple, Samsung, OnePlus, Xiaomi, POCO, ASUS ROG, iQOO, Realme, Vivo).

---

## 3. Technology Architecture
- **Frontend**: React + TypeScript + Tailwind CSS (Vite build system, Lucide Icons, Shadcn UI patterns).
- **Backend**: Python + FastAPI (Async REST endpoints, Pydantic validation, OpenAPI/Swagger).
- **Database**: PostgreSQL / SQLite (SQLAlchemy ORM, Alembic migrations).
- **Authentication**: JWT with secure HTTP-only cookies, password hashing (Argon2 / PBKDF2).
- **Payments**: Razorpay (India: UPI, NetBanking, Cards) + Stripe (International Cards). Webhook signature verification mandatory.
- **Digital Delivery**: Private file storage, single-use cryptographically signed download tokens with expiry and download counter limits.

---

## 4. UI/UX Identity: Black × Red Esports
- **Color Palette**:
  - Background: Deep Black `#07080a`, Charcoal `#0f1117`, Surface `#171a23`
  - Accents: Neon Esports Red `#ef4444`, Crimson `#dc2626`, Dark Red `#991b1b`
  - Text: Pure White `#f8fafc`, Cool Gray `#94a3b8`, Muted Gray `#64748b`
- **Typography**: Headings: Orbitron / Rajdhani. Body: Inter. Code/Stats: JetBrains Mono.
- **Rules**: Zero low-contrast red-on-black text traps. High contrast focus rings. 44px touch targets.
