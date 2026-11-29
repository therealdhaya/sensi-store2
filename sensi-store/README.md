# Sensi Store: Free Fire Sensitivity Marketplace

> **Perfect Sensitivity. Better Control. Your Gameplay.**  
> Complete digital e-commerce web platform for device-specific Free Fire sensitivity configurations, DPI benchmarks, and drag-shot guides.

---

## Features
- **Esports Black & Red Design System**: High-contrast, WCAG 2.1 AA compliant UI with glowing accents, designed specifically for mobile gamers.
- **3-Step Device Finder**: Instant selector (Android/iOS -> Phone Brand -> Exact Model) matching players with calibrated presets.
- **Dual Currency Engine**: Automatic support for INR (₹ paise) and USD ($ cents).
- **Automated Digital Delivery**: Single-use cryptographically signed download tokens generated upon verified payment.
- **Customer Account Portal**: My Orders and Downloads dashboard with instant `.txt` configuration downloads.
- **Admin Management Portal**: Real-time sales statistics, revenue tracking, and product catalog management.
- **Dual Backend Implementation**:
  1. Full **FastAPI + SQLAlchemy** backend architecture for production deployment.
  2. Zero-dependency **Python Standard Library REST API Server** (`server.py`) runnable instantly on any machine without third-party pip packages!

---

## Quickstart

### 1. Run Backend Server (Zero Dependencies Required)
```bash
python backend/app/server.py
# Server runs on http://localhost:8000
```

### 2. Run Database Initializer
```bash
python backend/app/database/init_db.py
# Seeds 26+ gaming smartphones & 5 sensitivity packs into backend/sensi_store.db
```

### 3. Run Frontend
```bash
cd frontend
npm install
npm run dev
# Frontend runs on http://localhost:3000
```
