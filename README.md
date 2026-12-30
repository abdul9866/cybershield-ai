# CyberShield AI

**AI-Powered Intelligent Cyber Fraud Detection, Risk Assessment and Prevention Platform**

> Final-Year B.Tech Computer Science & Engineering Project (Academic Year 2026–2027)  
> Author: Vadlamudi Tejaswini (23NE1A05P1), Tirumala Engineering College  
> Project Guide: P. Naga Priyanka  
> Base Paper: Chipa, Gamboa-Cruzado & Ramirez Villacorta, *"Mobile Applications for Cybercrime Prevention: A Comprehensive Systematic Review"*, IJACSA, Vol. 13, No. 10, 2022.

> **Important Disclaimer:** AI predictions are **probabilistic** and cannot guarantee detection of every fraud. CyberShield AI supports user decision-making and prepares incident summary drafts; it does **not** submit official police complaints. For cybercrime emergencies in India, call **1930** or visit **https://cybercrime.gov.in/**.

---

## Features & Implemented Modules

| # | Module | Status |
|---|--------|--------|
| 1 | **Authentication & RBAC** (Register, Login, Logout, JWT, Bcrypt, Forgot/Reset Password, Profile, Normal User vs Admin) | Complete |
| 2 | **User Dashboard** (Live DB stats, protection status, 4 quick scans, recent results, safety tips, PDF p.5 layout) | Complete |
| 3 | **SMS Fraud Detection** (Trained TF-IDF + Logistic Regression on UCI SMS + Indian Scam Supplement) | Complete |
| 4 | **Phishing URL Detection** (Trained **Logistic Regression v2.0.0-large** on **201,040** balanced PhiUSIIL URLs, 28 lexical features, SSRF-safe — never visits URLs) | Complete |
| 5 | **Centralized Risk Assessment Engine** (LOW 0–29, MEDIUM 30–69, HIGH 70–100; separate `model_confidence` & uncertain flag) | Complete |
| 6 | **Explainable AI (XAI)** (Exact token weights, matched scam patterns, lexical URL anomalies) | Complete |
| 7 | **Telugu & English Multilingual Support** (Full UI, navigation, results, explanations, guides, downloads in EN & తెలుగు) | Complete |
| 8 | **Screenshot Scanner (OCR)** (RapidOCR ONNX Runtime, JPG/PNG validation + magic bytes, in-memory processing) | Complete |
| 9 | **UPI QR Code Scanner** (OpenCV QR decoder, payee/UPI ID/amount inspection, fraud cues, never initiates payment) | Complete |
| 10 | **Scam-Type Explainer** (7 bilingual guides: Digital Arrest, Fake KYC, Fake Job, OTP, Bank Impersonation, Lottery, UPI/Payment) | Complete |
| 11 | **I've Been Scammed Mode** (Structured incident draft, EN/TE downloads, 1930 & cybercrime.gov.in checklist) | Complete |
| 12 | **Family Alert** (Trusted contacts with mandatory consent, high-level alerts without exposing raw messages, SMTP-ready) | Complete |
| 13 | **Scan History** (Search, type/risk filters, pagination, detail modal, delete single/all, user isolation) | Complete |
| 14 | **Incident Reports** (Saved drafts, detail preview, EN/TE download, status tracking) | Complete |
| 15 | **Settings** (PDF p.6 layout: Profile, Language, SMS preference + honest browser note, Alerts, Family Alert, Privacy, Dark/Light, Help 1930, Logout, Delete Account) | Complete |
| 16 | **Admin Analytics Dashboard** (Backend-enforced RBAC, live KPIs, 14-day stacked charts, category breakdown, ML metrics, user/report management, audit logs) | Complete |

---

## Real Machine Learning Evaluation Results

All metrics were produced reproducibly by `python -m ml.train_models` on held-out test splits with zero data leakage (full report in [`docs/ML_EVALUATION_REPORT.md`](docs/ML_EVALUATION_REPORT.md)).

### 1. SMS Fraud Detection — Pure UCI SMS Spam Collection (5,142 deduplicated messages)

| Model | Val F1 | Test Accuracy | Precision | Recall | F1-Score | FPR | Avg Latency |
|-------|--------|---------------|-----------|--------|----------|-----|-------------|
| **LogisticRegression (Selected)** | **0.9677** | 0.9896 | 0.9674 | 0.9468 | 0.9570 | 0.0044 | 0.042 ms |
| MultinomialNB | — | 0.9845 | 0.9881 | 0.8830 | 0.9326 | 0.0015 | 0.032 ms |
| LinearSVC (Calibrated) | — | 0.9883 | 0.9670 | 0.9362 | 0.9514 | 0.0044 | 0.041 ms |
| RandomForest | — | 0.9909 | 1.0000 | 0.9255 | 0.9613 | 0.0000 | 0.393 ms |

### 2. Phishing URL Detection — Production Model (`phishing_url_model.joblib` `v2.0.0-large`)

Trained on the **full balanced PhiUSIIL Phishing URL Dataset** (UCI ID 967; **201,040** unique URLs: 100,520 legitimate + 100,520 phishing; 30,156 held-out test URLs; 28 lexical SSRF-safe features). Full report in [`docs/LARGE_SCALE_BENCHMARK.md`](docs/LARGE_SCALE_BENCHMARK.md).

| Model (201,040 balanced URLs) | Val F1 | Test Accuracy | Precision | Recall | F1-Score | FPR | Avg Latency |
|-------|--------|---------------|-----------|--------|----------|-----|-------------|
| **LogisticRegression *(Active Production v2.0.0-large)*** | **0.9980** | **0.9975** | **0.9999** | 0.9952 | **0.9975** | **0.0001** | **0.0002 ms** |
| GradientBoosting *(Comparison)* | 0.9979 | 0.9975 | 0.9997 | 0.9954 | 0.9975 | 0.0003 | 0.0022 ms |
| RandomForest *(Comparison)* | 0.9975 | 0.9971 | 0.9996 | 0.9947 | 0.9971 | 0.0004 | 0.0031 ms |

*(Note: An earlier 24,000-sample `RandomForest v1.0.0` baseline is archived in `docs/ML_EVALUATION_REPORT.md` for comparison only. `backend/app/db/init_db.py` now syncs Admin Dashboard metrics directly from the actual loaded `.joblib` artifacts.)*

---

## Project Scope Audit (vs. Proposal)

| Component | Status | Notes |
|-----------|--------|-------|
| **React Web Application** | **Implemented** | Complete accessibility-first UI: Simple/Advanced modes, Traffic-Light results, Telugu TTS, Unified Smart Scanner, Picture Scam Guides, EN/TE switch, Admin Analytics |
| **FastAPI Backend + ML + OCR + QR** | **Implemented** | REST APIs, JWT/RBAC, SSRF-safe lexical URL model (`v2.0.0-large`), SMS model (`v1.0.0`), RapidOCR, OpenCV QR decoder |
| **PostgreSQL Schema + Alembic** | **Implemented** | 11 normalized tables (`database/schema.sql`, `0001_initial_schema.py`); live Supabase DB awaits user credentials |
| **Speak Your Problem (Telugu STT)** | **Future-Ready Stub** | Architecture endpoint `GET /api/speech/status` & `POST /api/speech/transcribe-draft` (returns `501` until approved provider configured) |
| **External Alerts & Threat Intel** | **Optional / Env-Ready** | SMTP, Twilio, Google Safe Browsing & VirusTotal activate when keys are supplied |
| **Android App (Flutter)** | **Future Module** | Scoped in proposal; **not implemented** in this web repository |
| **Chrome Extension (JavaScript)** | **Future Module** | Scoped in proposal; **not implemented** in this web repository |

---

## Project Structure

```text
cybershield-ai/
├── frontend/              # React + TypeScript + Vite + Tailwind CSS
├── backend/               # FastAPI + SQLAlchemy + Alembic + REST APIs + Dockerfile
├── ml/                    # Shared feature extractors, Indian supplement & training script
├── datasets/              # Raw & processed datasets (large raw CSV gitignored)
├── trained_models/        # Saved .joblib artifacts + evaluation_report.json
├── docs/                  # ML Evaluation Report & Complete Project Documentation
├── deployment/            # render.yaml Blueprint
├── tests/                 # Automated pytest end-to-end tests
├── docker-compose.yml     # Local PostgreSQL + FastAPI + Vite stack
├── .env.example           # Environment variable template (never commit real .env)
└── README.md
```

---

## Local Development Setup

### 1. Backend (FastAPI)

```bash
cd backend
pip install -r requirements.txt
# Optional: copy ../.env.example to ../.env and update secrets
uvicorn app.main:app --reload --port 8000
```

- API Base URL: `http://localhost:8000/api`
- Swagger UI Docs: `http://localhost:8000/docs`
- **Secure Admin Creation (no hardcoded credentials):**
  ```bash
  cd backend
  python scripts/create_admin.py
  ```

### 2. Frontend (React + Vite)

```bash
cd frontend
npm install
npm run dev
```

- Web App: `http://localhost:5173` (proxies `/api` to `http://localhost:8000`)

### 3. Re-train ML Models (Optional)

```bash
# Place uci_sms_spam.tsv and phiusiil_urls.csv under datasets/raw/
python -m ml.train_models
```

### 4. Run Automated Tests

```bash
# Backend + ML + OCR + QR unit & integration tests (8/8 passing)
python -m pytest tests/ -v

# Frontend component tests (Vitest + React Testing Library, 4/4 passing)
cd frontend && npm test

# Alembic database migration verification
cd backend && python -m alembic upgrade head
```

---

## Live Application Screenshots

Actual screenshots captured from the running application (`http://localhost:5173`):

| Screen | Screenshot |
|--------|------------|
| Login (EN/TE, Dark/Light, 1930 banner) | ![Login](docs/screenshots/01_login.png) |
| User Dashboard (PDF p.5 layout) | ![Dashboard](docs/screenshots/02_dashboard.png) |
| SMS Fraud Scan (English, XAI weights) | ![SMS EN](docs/screenshots/03_sms_scan_en.png) |
| SMS Fraud Scan (Telugu Unicode) | ![SMS TE](docs/screenshots/04_sms_scan_te.png) |
| Phishing URL Scan (SSRF-Safe) | ![URL Scan](docs/screenshots/05_url_scan.png) |
| Notifications Bell Popover | ![Notifications](docs/screenshots/06_notifications.png) |
| Settings (PDF p.6 layout) | ![Settings](docs/screenshots/07_settings.png) |
| Admin Analytics Overview | ![Admin Overview](docs/screenshots/08_admin_overview.png) |
| Admin ML Model Performance | ![Admin Models](docs/screenshots/09_admin_models.png) |
| Picture-Based Scam Guides | ![Picture Guides](docs/screenshots/10_guides_pictures.png) |

---

## Cloud Deployment Guide (Supabase + Render + Vercel)

1. **Database — Supabase PostgreSQL**
   - Create a free project at [supabase.com](https://supabase.com/).
   - Copy the pooled PostgreSQL connection string (`postgresql://postgres.<ref>:<password>@aws-0-<region>.pooler.supabase.com:6543/postgres`).
2. **Backend — Render**
   - Push this repository to GitHub.
   - In Render, click **New → Blueprint** and select this repository (`deployment/render.yaml`).
   - Set environment variables: `DATABASE_URL` (Supabase string), `CORS_ORIGINS` (your Vercel URL), `INITIAL_ADMIN_EMAIL`, `INITIAL_ADMIN_PASSWORD`, `FRONTEND_BASE_URL` (and optionally `SMTP_*` / `TWILIO_*`).
   - Verify `https://<your-render-service>.onrender.com/api/health`.
3. **Frontend — Vercel**
   - Import the GitHub repository in [vercel.com](https://vercel.com/).
   - Set **Root Directory** to `frontend`.
   - Set Environment Variable `VITE_API_BASE_URL` = `https://<your-render-service>.onrender.com/api`.
   - Deploy! `frontend/vercel.json` handles SPA routing and security headers.

---

## Security & Privacy Highlights

- Bcrypt password hashing (12 rounds) + JWT Bearer auth + Backend-enforced RBAC.
- Strict user data isolation on scan history, reports, contacts, and notifications.
- Purely lexical phishing URL scanning (**never fetches URLs** — eliminates SSRF).
- Sensitive OTP/card/Aadhaar redaction before storing scan summaries or reports.
- Upload magic-byte verification (JPG/PNG only, 5 MB limit) & in-memory OCR/QR processing.
- Rate limiting on scan endpoints + HTTP security response headers (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`).
