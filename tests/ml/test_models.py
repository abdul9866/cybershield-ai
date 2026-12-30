"""Unit tests for CyberShield AI ML models, feature extraction, and redaction."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "backend"))

from ml.feature_extractors import (
    URL_FEATURE_NAMES,
    clean_sms_text,
    extract_url_features,
    redact_sensitive_text,
    url_feature_vector_list,
)
from app.services.risk_engine import get_risk_engine


def test_url_feature_vector_shape_and_types():
    feats = extract_url_features("https://sbi-kyc-update.xyz/login?ref=123")
    vec = url_feature_vector_list(feats)
    assert len(vec) == len(URL_FEATURE_NAMES) == 28
    assert feats["vector"]["brand_in_wrong_place"] == 1
    assert feats["vector"]["has_suspicious_tld"] == 1
    assert feats["vector"]["uses_https"] == 1


def test_ip_and_punycode_detection():
    ip_feats = extract_url_features("http://192.168.1.10/login")
    assert ip_feats["vector"]["has_ip_address"] == 1
    assert ip_feats["vector"]["uses_https"] == 0

    puny_feats = extract_url_features("https://xn--sb-kva.com/login")
    assert puny_feats["vector"]["has_punycode"] == 1


def test_sms_cleaning_and_otp_redaction():
    cleaned = clean_sms_text("Call 9876543210 OTP 482910 visit https://bad.xyz")
    assert "phonetoken" in cleaned
    assert "numtoken" in cleaned
    assert "urltoken" in cleaned

    red1 = redact_sensitive_text("Your OTP for login is 482910. Do not share.")
    assert "482910" not in red1 and "[REDACTED]" in red1
    red2 = redact_sensitive_text("Card 4111 2222 3333 4444 charged")
    assert "4111" not in red2 and "[REDACTED-NUMBER]" in red2


def test_models_loaded_and_evaluation_report_valid():
    eng = get_risk_engine()
    assert eng.models_ready["sms_fraud_model"] is True
    assert eng.models_ready["phishing_url_model"] is True

    report_path = ROOT / "trained_models" / "evaluation_report.json"
    report = json.loads(report_path.read_text(encoding="utf-8"))
    assert report["sms_fraud"]["production_model_evaluation"]["pure_uci_test"]["f1_score"] > 0.90
    assert report["phishing_url"]["production_model_evaluation"]["f1_score"] > 0.95


def test_risk_engine_edge_cases():
    eng = get_risk_engine()
    # Friendly message stays LOW
    low = eng.assess_sms("Hi Mom, I reached home safely and will have dinner soon.")
    assert low.risk_level == "LOW"
    assert low.risk_score < 30

    # Digital arrest is HIGH with Telugu explanation
    high = eng.assess_sms("CBI Notice: You are under digital arrest for money laundering. Transfer funds to RBI safe account.")
    assert high.risk_level == "HIGH"
    assert high.scam_category == "digital_arrest"
    assert any("\u0c00" <= ch <= "\u0c7f" for ch in high.explanation_te)

    # Risk score and model confidence remain strictly distinct fields in range
    assert 0 <= high.risk_score <= 100
    assert 0.0 <= high.model_confidence <= 1.0

    # Shortened phishing URL flagged >= MEDIUM
    short_u = eng.assess_url("http://bit.ly/free-prize-winner")
    assert short_u.risk_score >= 30
    assert short_u.extracted_details["url_fetched"] is False
