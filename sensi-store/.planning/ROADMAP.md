# Sensi Store Development Roadmap

## Phase 1: Foundation & Design System (CRITICAL)
- [ ] Initialize repository structure and development environment.
- [ ] Establish UI/UX Pro Max Esports Black & Red Design System (`MASTER.md`).
- [ ] Backend FastAPI application foundation with SQLAlchemy database models and schemas.
- [ ] Device & Product initial seed data (Samsung, iPhone, OnePlus, POCO, etc.).
- [ ] Frontend Vite + React + TypeScript + Tailwind foundation with esports theme tokens.
- **Status:** IN_PROGRESS

## Phase 2: Customer Storefront & Catalog
- [ ] Responsive Esports Header & Bottom Navigation.
- [ ] High-impact Hero Banner with call-to-actions.
- [ ] Interactive 3-step Device Finder (OS -> Brand -> Model).
- [ ] Product Catalogue with filtering, sorting, and search.
- [ ] Product Detail Page with sensitivity preview, specs, and compatibility badge.
- **Status:** PENDING

## Phase 3: Cart, Checkout & User Accounts
- [ ] Global Cart Context with slide-over drawer and coupon application.
- [ ] Dual-currency pricing display (INR ₹ / USD $).
- [ ] Checkout page with guest and registered customer flows.
- [ ] User authentication (JWT, registration, login, profile management).
- [ ] Customer dashboard (`/account`, `/account/orders`, `/account/downloads`).
- **Status:** PENDING

## Phase 4: Payment Gateway & Webhook Verification
- [ ] Payment session creation endpoint (Razorpay + Stripe).
- [ ] Webhook signature verification and idempotent order state transition.
- [ ] Payment statuses (PENDING, PROCESSING, PAID, FAILED, REFUNDED).
- [ ] Security audit against client-side tampering.
- **Status:** PENDING

## Phase 5: Automated Digital Delivery System
- [ ] Entitlement generator upon verified payment.
- [ ] Time-limited, signed download token generator.
- [ ] Sensitivity PDF/TXT digital asset generator and secure file server.
- [ ] Show paid order access in the customer dashboard without product delivery emails.
- [ ] Delivery retry mechanism and audit logging.
- **Status:** PENDING

## Phase 6: Admin Dashboard & Management
- [ ] Protected `/admin` layout with Role-Based Access Control (RBAC).
- [ ] Real-time Analytics overview (revenue, orders, conversion, top devices).
- [ ] Product Management (Create, Edit, Archive, Pricing, Sensitivity assignment).
- [ ] Device Database Manager (Add brands, models, compatibility status).
- [ ] Order & Coupon Manager.
- **Status:** PENDING

## Phase 7: Verification, Hardening & Launch Readiness
- [ ] WCAG 2.1 AA accessibility audit with `ui-ux-audit`.
- [ ] End-to-end purchasing and delivery test simulation.
- [ ] Responsive cross-device testing (Mobile, Tablet, Desktop).
- [ ] Performance and SEO meta tags optimization.
- **Status:** PENDING
