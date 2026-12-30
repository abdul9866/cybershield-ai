# CyberShield AI — Complete Project Documentation

**Project Title:** CyberShield AI — AI-Powered Intelligent Cyber Fraud Detection, Risk Assessment and Prevention Platform  
**Author:** Vadlamudi Tejaswini (23NE1A05P1), Department of CSE, Tirumala Engineering College  
**Project Guide:** P. Naga Priyanka  
**Academic Year:** 2026–2027

---

## 1. Project Overview
CyberShield AI is a full-stack, bilingual (English and Telugu) cybersecurity web platform that empowers everyday mobile and web users to inspect suspicious SMS messages, phishing URLs, screenshots (OCR), and UPI QR codes before acting.

## 2. Problem Statement
Growing reliance on mobile devices for UPI payments, banking, and communication has exposed users to sophisticated cyber fraud (digital arrest threats, fake KYC links, OTP scams, fake job tasks, and deceptive UPI QR codes). Most users cannot reliably distinguish fraudulent content from legitimate communication or navigate official reporting channels after being deceived.

## 3. Objectives
- Detect fraudulent SMS messages and phishing URLs using genuine, reproducible ML pipelines.
- Calculate an interpretable risk score (LOW 0–29, MEDIUM 30–69, HIGH 70–100) separated from model confidence.
- Explain detection reasons transparently in both **English and Telugu**.
- Support screenshot OCR and UPI QR inspection without initiating payments or visiting malicious links.
- Guide victims through official Indian reporting steps (**1930** and **https://cybercrime.gov.in/**).
- Provide protected administrative analytics and live model performance monitoring.

## 4. Literature Survey
**Base Paper:** Chipa, I. H., Gamboa-Cruzado, J., & Ramirez Villacorta, J. (2022). *"Mobile Applications for Cybercrime Prevention: A Comprehensive Systematic Review."* International Journal of Advanced Computer Science and Applications (IJACSA), Vol. 13, No. 10, pp. 73–82.
- Methodology: Kitchenham & Charters SLR across 7 academic databases (68 peer-reviewed studies from 2017–2022).
- Key findings: **Machine Learning (26.4%, 19 papers)** is the most applied cybercrime detection technique; **Malware (14.2%, 39 papers)** and **Phishing (11.3%, 31 papers)** are the most frequently addressed crime categories, followed by Social Engineering (8.4%), Identity Theft (6.9%), and Online Fraud (4.7%).

## 5. Research Gap
The base paper systematically maps cybercrime modalities and ML techniques but does not implement or empirically evaluate an integrated, user-friendly, multilingual prevention application combining detection, explainability, OCR/QR scanning, and victim incident assistance. CyberShield AI bridges this gap with a working, tested, deployable platform.

## 6. Proposed System & Architecture
```text
User Input (SMS | URL | Screenshot Image | UPI QR Image)
        │
        ▼
React + TypeScript + Tailwind CSS Frontend (EN / తెలుగు, Dark / Light)
        │  (JWT Bearer Auth + HTTPS REST API)
        ▼
FastAPI Backend (Validation, Rate Limiting, Security Headers, RBAC)
   ├── RapidOCR ONNX Runtime (in-memory screenshot text extraction)
   ├── OpenCV QRCodeDetector (UPI URI decoding & payee inspection)
   ├── Shared Lexical Feature Extractor (SSRF-safe — never visits URLs)
   ├── SMS Fraud Model (TF-IDF 1–2 grams + Logistic Regression v1.0.0 — 5,268 msgs)
   ├── Phishing URL Model (Logistic Regression v2.0.0-large — 201,040 balanced PhiUSIIL URLs)
   └── Centralized Risk Assessment & Bilingual Explainable AI Engine
        │
        ▼
PostgreSQL (10 normalized tables + auth_tokens, Alembic-compatible)
   ├── User Dashboard, Scan History, Incident Reports, Settings, Family Alerts
   └── Protected Admin Analytics & Model Performance Dashboard
```

## 7. Normalized Database Schema
1. `users` — Account credentials (bcrypt hash), role (`user` / `admin`), active status.
2. `user_profiles` — Full name, optional phone, preferred language (`en`/`te`).
3. `user_settings` — Language, SMS scanning preference, alerts, family alerts, data retention, theme.
4. `auth_tokens` — SHA-256 hashed password reset & email verification tokens with expiry.
5. `scan_records` — Scan type (`sms`/`url`/`image`/`qr`), redacted summary, extracted text, metadata.
6. `detection_results` — Risk score (0–100), risk level, category, model confidence, XAI indicators, EN/TE explanations & recommendations.
7. `incident_reports` — Reference code, category, channel, loss amount, status, EN/TE downloadable summaries.
8. `trusted_contacts` — Family alert contacts with mandatory consent flag and timestamp.
9. `notifications` — In-app/external delivery logs for high-risk alerts and family alerts.
10. `model_versions` — Real evaluation metrics (accuracy, precision, recall, F1, FPR, latency, confusion matrix).
11. `admin_audit_logs` — Immutable log of administrative actions (user deactivation, report status updates).

## 8. API Documentation
Interactive OpenAPI / Swagger UI is auto-generated at `/docs` (and ReDoc at `/redoc`).
- **Auth:** `POST /api/auth/register`, `POST /api/auth/login`, `POST /api/auth/logout`, `GET /api/auth/me`, `PUT /api/auth/profile`, `POST /api/auth/forgot-password`, `POST /api/auth/reset-password`, `DELETE /api/auth/account`
- **Scanning & Content:** `POST /api/scan/sms`, `POST /api/scan/url`, `POST /api/scan/image`, `POST /api/scan/qr`, `GET /api/dashboard`, `GET /api/scam-guides`
- **History:** `GET /api/history`, `GET /api/history/{id}`, `DELETE /api/history/{id}`, `DELETE /api/history`
- **Reports:** `POST /api/reports`, `GET /api/reports`, `GET /api/reports/{id}`, `PUT /api/reports/{id}`, `GET /api/reports/{id}/download?lang=en|te`, `DELETE /api/reports/{id}`
- **Settings & Family Alert:** `GET /api/settings`, `PUT /api/settings`, `GET/POST/DELETE /api/family/contacts`, `POST /api/family/alert`, `GET /api/notifications`, `POST /api/notifications/{id}/read`
- **Admin (RBAC-protected):** `GET /api/admin/dashboard`, `GET /api/admin/analytics`, `GET /api/admin/users`, `PATCH /api/admin/users/{id}`, `GET /api/admin/reports`, `PATCH /api/admin/reports/{id}`, `GET /api/admin/model-performance`, `GET /api/admin/audit-logs`

## 9. ML Methodology, Datasets & Evaluation
See [`docs/ML_EVALUATION_REPORT.md`](ML_EVALUATION_REPORT.md) for the complete training methodology, dataset licenses, class distributions, zero-leakage stratified splits, model comparison tables, confusion matrices, and latency measurements.

## 10. Limitations & Future Enhancements
### Known Limitations
- Predictions are probabilistic and depend on training data; novel zero-day scams may evade detection.
- Standard web browsers cannot autonomously read SMS inboxes; users must paste messages or upload screenshots.
- The CyberShield-IN supplemental SMS set is a curated demonstration corpus covering modern Indian scam types absent from the 2011 UCI dataset; its holdout metrics are reported separately from the pure UCI benchmark.
- Live email/SMS family alerts and password-reset emails require configuring external SMTP/Twilio credentials.

### Future Enhancements & Proposal Scope Status
- **Implemented:** React web application, FastAPI backend, ML models, OCR, UPI QR, EN/TE accessibility, Admin dashboard.
- **Future-ready stub (not activated):** Speak Your Problem (Telugu speech-to-text, `POST /api/speech/transcribe-draft`).
- **Not yet implemented (Future Scope):** Native Android companion app (Flutter) and JavaScript Chrome extension sharing this FastAPI backend.
- Additional regional Indian languages (Hindi, Tamil, Kannada, Malayalam).
- Voice-call scam audio detection (transcribe & classify call audio).
- On-device lightweight quantized ML models for offline privacy-preserving screening.

## 11. Conclusion
CyberShield AI successfully translates findings from cybercrime prevention research into a practical, explainable, bilingual, security-hardened web platform combining genuine machine learning, screenshot OCR, UPI QR inspection, victim reporting guidance, and administrative analytics.
