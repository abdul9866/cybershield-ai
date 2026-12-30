"""Comprehensive end-to-end automated tests for CyberShield AI backend, ML, OCR & QR."""

from __future__ import annotations

import io
import os
import secrets
import sys
from pathlib import Path

import pytest
import qrcode
from fastapi.testclient import TestClient
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent.parent
BACKEND_DIR = ROOT / "backend"
sys.path.insert(0, str(BACKEND_DIR))
sys.path.insert(0, str(ROOT))

# Use isolated temporary SQLite database & ephemeral runtime admin password for testing
TEST_DB = ROOT / "tests" / "test_cybershield.db"
TEST_ADMIN_EMAIL = "admin@cybershield.app"
TEST_ADMIN_PASSWORD = f"Test-{secrets.token_urlsafe(18)}"
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB.as_posix()}"
os.environ["INITIAL_ADMIN_EMAIL"] = TEST_ADMIN_EMAIL
os.environ["INITIAL_ADMIN_PASSWORD"] = TEST_ADMIN_PASSWORD
os.environ["RATE_LIMIT_SCAN_PER_MINUTE"] = "200"

from app.db.init_db import ensure_tables, seed_initial_admin, sync_model_versions  # noqa: E402
from app.db.session import SessionLocal  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture(scope="module")
def client():
    if TEST_DB.exists():
        TEST_DB.unlink()
    ensure_tables()
    db = SessionLocal()
    seed_initial_admin(db)
    sync_model_versions(db)
    db.close()

    with TestClient(app) as c:
        yield c

    # Dispose engine and clean up temp DB
    from app.db.session import engine
    engine.dispose()
    if TEST_DB.exists():
        TEST_DB.unlink()


def _auth_headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def _make_text_screenshot_png(text_lines: list[str]) -> bytes:
    img = Image.new("RGB", (900, 260), color=(255, 255, 255))
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.load_default(size=24)
    except TypeError:
        font = ImageFont.load_default()
    y = 30
    for line in text_lines:
        draw.text((30, y), line, fill=(10, 10, 10), font=font)
        y += 42
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _make_qr_png(payload: str) -> bytes:
    qr = qrcode.QRCode(box_size=10, border=4)
    qr.add_data(payload)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white").convert("RGB")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def test_health_and_models_loaded(client: TestClient):
    r = client.get("/api/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["models_loaded"]["sms_fraud_model"] is True
    assert body["models_loaded"]["phishing_url_model"] is True


def test_scam_guides_bilingual(client: TestClient):
    r = client.get("/api/scam-guides")
    assert r.status_code == 200
    guides = r.json()["guides"]
    assert len(guides) == 7
    ids = {g["id"] for g in guides}
    assert {"digital_arrest", "fake_kyc", "fake_job", "otp_scam", "bank_impersonation", "lottery_scam", "payment_scam"} == ids
    # Verify Telugu Unicode content present
    for g in guides:
        assert any("\u0c00" <= ch <= "\u0c7f" for ch in g["title_te"])


def test_auth_and_full_workflows(client: TestClient):
    # Register User A
    reg_a = client.post("/api/auth/register", json={
        "full_name": "Tejaswini Test",
        "email": "usera@example.com",
        "password": "UserAPass123!",
        "preferred_language": "en",
    })
    assert reg_a.status_code == 201
    token_a = reg_a.json()["access_token"]
    assert reg_a.json()["user"]["role"] == "user"

    # Duplicate register fails
    dup = client.post("/api/auth/register", json={
        "full_name": "Dup",
        "email": "usera@example.com",
        "password": "UserAPass123!",
    })
    assert dup.status_code == 409

    # Register User B for isolation check
    reg_b = client.post("/api/auth/register", json={
        "full_name": "Second User",
        "email": "userb@example.com",
        "password": "UserBPass123!",
    })
    assert reg_b.status_code == 201
    token_b = reg_b.json()["access_token"]

    # Wrong password rejected
    bad_login = client.post("/api/auth/login", json={"email": "usera@example.com", "password": "wrong"})
    assert bad_login.status_code == 401

    # Unauthenticated access rejected
    assert client.get("/api/dashboard").status_code == 401

    # RBAC: normal user CANNOT access admin endpoints
    assert client.get("/api/admin/dashboard", headers=_auth_headers(token_a)).status_code == 403
    assert client.get("/api/admin/users", headers=_auth_headers(token_a)).status_code == 403

    # --- SMS Scans ---
    sms_scam = client.post("/api/scan/sms", headers=_auth_headers(token_a), json={
        "message": "URGENT: CBI Mumbai Police has registered money laundering case on your Aadhaar. Stay on Skype video call for digital arrest verification and transfer money to RBI safe account.",
        "language": "te",
    })
    assert sms_scam.status_code == 200
    s_data = sms_scam.json()
    assert s_data["risk_level"] == "HIGH"
    assert s_data["risk_score"] >= 70
    assert s_data["scam_category"] == "digital_arrest"
    assert any("\u0c00" <= ch <= "\u0c7f" for ch in s_data["explanation"])
    scan_a_id = s_data["scan_id"]

    sms_otp_redact = client.post("/api/scan/sms", headers=_auth_headers(token_a), json={
        "message": "Your OTP for HDFC NetBanking login is 482910. NEVER share this OTP with anyone. Bank employees never ask for OTP.",
        "language": "en",
    })
    assert sms_otp_redact.status_code == 200
    assert sms_otp_redact.json()["risk_level"] == "LOW"
    # Verify raw OTP was redacted from stored summary
    assert "482910" not in sms_otp_redact.json()["input_summary"]

    # --- URL Scans ---
    url_phish = client.post("/api/scan/url", headers=_auth_headers(token_a), json={
        "url": "https://sbi-kyc-update.xyz/login/verify",
    })
    assert url_phish.status_code == 200
    assert url_phish.json()["risk_level"] == "HIGH"
    assert url_phish.json()["extracted_details"]["url_fetched"] is False

    url_ssrf = client.post("/api/scan/url", headers=_auth_headers(token_a), json={
        "url": "http://169.254.169.254/latest/meta-data/",
    })
    assert url_ssrf.status_code == 200
    assert url_ssrf.json()["risk_level"] == "HIGH"

    url_legit = client.post("/api/scan/url", headers=_auth_headers(token_a), json={
        "url": "https://www.sbi.co.in/web/personal-banking",
    })
    assert url_legit.status_code == 200
    assert url_legit.json()["risk_level"] == "LOW"

    # --- User Data Isolation ---
    assert client.get(f"/api/history/{scan_a_id}", headers=_auth_headers(token_b)).status_code == 404
    assert client.delete(f"/api/history/{scan_a_id}", headers=_auth_headers(token_b)).status_code == 404

    # --- Screenshot OCR Scan ---
    png_bytes = _make_text_screenshot_png([
        "Dear customer your SBI account",
        "will be blocked today due to KYC.",
        "Update PAN at http://sbi-kyc-update.xyz",
    ])
    ocr_resp = client.post(
        "/api/scan/image",
        headers=_auth_headers(token_a),
        files={"file": ("scam_sms.png", png_bytes, "image/png")},
    )
    assert ocr_resp.status_code == 200, ocr_resp.text
    ocr_data = ocr_resp.json()
    assert ocr_data["scan_type"] == "image"
    assert ocr_data["risk_level"] == "HIGH"
    assert "sbi" in ocr_data["extracted_text"].lower()

    # Spoofed upload rejected
    bad_file = client.post(
        "/api/scan/image",
        headers=_auth_headers(token_a),
        files={"file": ("evil.png", b"not a real png file!", "image/png")},
    )
    assert bad_file.status_code == 400

    # --- UPI QR Code Scan ---
    qr_bytes = _make_qr_png("upi://pay?pa=scammer99@ybl&pn=RefundClaim&am=4999&cu=INR&tn=Cashback%20Refund")
    qr_resp = client.post(
        "/api/scan/qr",
        headers=_auth_headers(token_a),
        files={"file": ("upi_qr.png", qr_bytes, "image/png")},
    )
    assert qr_resp.status_code == 200, qr_resp.text
    qr_data = qr_resp.json()
    assert qr_data["scan_type"] == "qr"
    assert qr_data["extracted_details"]["upi_id"] == "scammer99@ybl"
    assert qr_data["extracted_details"]["payee_name"] == "RefundClaim"
    assert qr_data["extracted_details"]["amount"] == 4999.0
    assert qr_data["extracted_details"]["payment_initiated"] is False
    assert qr_data["risk_level"] in ("MEDIUM", "HIGH")

    # --- Dashboard reflects actual DB counts ---
    dash = client.get("/api/dashboard", headers=_auth_headers(token_a))
    assert dash.status_code == 200
    assert dash.json()["total_scans"] >= 7
    assert dash.json()["high_risk_alerts"] >= 4

    # --- Incident Reports ---
    rep = client.post("/api/reports", headers=_auth_headers(token_a), json={
        "scan_id": scan_a_id,
        "category": "digital_arrest",
        "description": "Received threatening call claiming CBI digital arrest on my Aadhaar.",
        "incident_date": "2026-12-30",
        "channel": "Phone Call",
        "suspected_contact": "+91 9876543210",
        "financial_loss_amount": 0,
    })
    assert rep.status_code == 201
    rep_id = rep.json()["id"]
    dl_en = client.get(f"/api/reports/{rep_id}/download?lang=en", headers=_auth_headers(token_a))
    assert dl_en.status_code == 200 and "1930" in dl_en.text and "cybercrime.gov.in" in dl_en.text
    dl_te = client.get(f"/api/reports/{rep_id}/download?lang=te", headers=_auth_headers(token_a))
    assert dl_te.status_code == 200 and any("\u0c00" <= ch <= "\u0c7f" for ch in dl_te.text)

    # --- Trusted Contact Consent & Family Alert ---
    no_consent = client.post("/api/family/contacts", headers=_auth_headers(token_a), json={
        "name": "Mom", "relationship_label": "Mother", "email": "mom@example.com", "consent_given": False
    })
    assert no_consent.status_code == 400

    contact = client.post("/api/family/contacts", headers=_auth_headers(token_a), json={
        "name": "Mom", "relationship_label": "Mother", "email": "mom@example.com", "consent_given": True
    })
    assert contact.status_code == 201
    contact_id = contact.json()["id"]

    # Enable family alert in settings
    upd = client.put("/api/settings", headers=_auth_headers(token_a), json={"family_alert_enabled": True, "language": "te"})
    assert upd.status_code == 200 and upd.json()["family_alert_enabled"] is True

    alert = client.post("/api/family/alert", headers=_auth_headers(token_a), json={
        "contact_id": contact_id, "scan_id": scan_a_id
    })
    assert alert.status_code == 200
    assert "digital_arrest" in alert.json()["message"]

    # --- Admin Analytics & Audit Logs ---
    admin_login = client.post("/api/auth/login", json={
        "email": TEST_ADMIN_EMAIL, "password": TEST_ADMIN_PASSWORD
    })
    assert admin_login.status_code == 200
    admin_token = admin_login.json()["access_token"]

    adash = client.get("/api/admin/dashboard", headers=_auth_headers(admin_token))
    assert adash.status_code == 200
    assert adash.json()["total_users"] >= 3
    assert adash.json()["total_scans"] >= 7

    aana = client.get("/api/admin/analytics?days=14", headers=_auth_headers(admin_token))
    assert aana.status_code == 200 and len(aana.json()["daily_activity"]) == 14

    amp = client.get("/api/admin/model-performance", headers=_auth_headers(admin_token))
    assert amp.status_code == 200
    active_models = {m["model_type"]: m for m in amp.json()["models"] if m["is_active"]}
    assert "sms_fraud" in active_models and "phishing_url" in active_models
    # Verify Admin Dashboard strictly matches actual loaded .joblib artifacts!
    assert active_models["phishing_url"]["version"] == "2.0.0-large"
    assert "LogisticRegression" in active_models["phishing_url"]["algorithm"]
    assert active_models["phishing_url"]["dataset_size"] == 201040

    # --- Unified Smart Scanner ('ONE BIG CHECK BUTTON') ---
    smart_url = client.post(
        "/api/scan/smart",
        headers=_auth_headers(token_a),
        data={"text": "https://sbi-kyc-update.xyz/login", "hint_type": "auto", "language": "en"},
    )
    assert smart_url.status_code == 200
    assert smart_url.json()["detected_input_type"] == "url"
    assert smart_url.json()["risk_level"] == "HIGH"

    smart_sms = client.post(
        "/api/scan/smart",
        headers=_auth_headers(token_a),
        data={"text": "CBI police digital arrest money laundering transfer immediately", "hint_type": "auto", "language": "te"},
    )
    assert smart_sms.status_code == 200
    assert smart_sms.json()["detected_input_type"] == "sms"
    assert smart_sms.json()["risk_level"] == "HIGH"

    smart_ambig = client.post(
        "/api/scan/smart",
        headers=_auth_headers(token_a),
        data={"text": "sbi.xyz check", "hint_type": "auto"},
    )
    assert smart_ambig.status_code == 200 and smart_ambig.json()["ambiguous"] is True

    smart_qr = client.post(
        "/api/scan/smart",
        headers=_auth_headers(token_a),
        data={"hint_type": "auto"},
        files={"file": ("qr.png", qr_bytes, "image/png")},
    )
    assert smart_qr.status_code == 200 and smart_qr.json()["detected_input_type"] == "qr"

    # --- Future-ready Speech Module Status (must not call paid services) ---
    sp = client.get("/api/speech/status", headers=_auth_headers(token_a))
    assert sp.status_code == 200 and sp.json()["status"] == "future_ready_not_configured"
    sp_post = client.post("/api/speech/transcribe-draft", headers=_auth_headers(token_a))
    assert sp_post.status_code == 501

    # --- Admin report status update & audit log ---
    upd_rep = client.patch(
        f"/api/admin/reports/{rep_id}",
        headers=_auth_headers(admin_token),
        json={"status": "saved"},
    )
    assert upd_rep.status_code == 200 and upd_rep.json()["status"] == "saved"
    logs = client.get("/api/admin/audit-logs", headers=_auth_headers(admin_token))
    assert logs.status_code == 200 and len(logs.json()["logs"]) >= 1

    # --- Email verification invalid token cleanly returns 400 ---
    bad_verify = client.post("/api/auth/verify-email", json={"token": "invalid-token-123456789"})
    assert bad_verify.status_code == 400
