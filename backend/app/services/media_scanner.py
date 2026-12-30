"""Screenshot OCR (RapidOCR) and UPI QR code decoding (OpenCV) services.

Images are processed purely in-memory and never persisted to disk unnecessarily.
"""

from __future__ import annotations

import io
import re
from typing import Any, Optional
from urllib.parse import parse_qs, unquote, urlparse

import cv2
import numpy as np
from PIL import Image

from app.services.risk_engine import AssessmentOutput, get_risk_engine
from app.services.scam_content import RECOMMENDATIONS

# Lazy singleton for RapidOCR so startup stays fast
_ocr_engine: Any = None


def _get_ocr_engine() -> Any:
    global _ocr_engine
    if _ocr_engine is None:
        from rapidocr_onnxruntime import RapidOCR
        _ocr_engine = RapidOCR()
    return _ocr_engine


def _bytes_to_cv2_image(image_bytes: bytes) -> np.ndarray:
    pil_img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    arr = np.array(pil_img)
    return cv2.cvtColor(arr, cv2.COLOR_RGB2BGR)


def extract_text_from_image(image_bytes: bytes) -> tuple[str, float]:
    """Extract text from JPG/PNG screenshot bytes using RapidOCR ONNX Runtime."""
    img = _bytes_to_cv2_image(image_bytes)
    ocr = _get_ocr_engine()
    result, _elapse = ocr(img)
    if not result:
        return "", 0.0

    lines: list[str] = []
    confidences: list[float] = []
    for item in result:
        # item = [box, text, confidence]
        if len(item) >= 3 and item[1]:
            lines.append(str(item[1]).strip())
            try:
                confidences.append(float(item[2]))
            except (TypeError, ValueError):
                pass

    extracted = "\n".join(lines).strip()
    avg_conf = sum(confidences) / len(confidences) if confidences else 0.0
    return extracted, round(avg_conf, 3)


def decode_qr_from_image(image_bytes: bytes) -> Optional[str]:
    """Decode QR code payload from image bytes using OpenCV (tries multi-scale & threshold)."""
    img = _bytes_to_cv2_image(image_bytes)
    detector = cv2.QRCodeDetector()

    # Pass 1: raw image
    data, _pts, _ = detector.detectAndDecode(img)
    if data:
        return data.strip()

    # Pass 2: grayscale + adaptive contrast
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    data, _pts, _ = detector.detectAndDecode(gray)
    if data:
        return data.strip()

    # Pass 3: Otsu binary threshold
    _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    data, _pts, _ = detector.detectAndDecode(thresh)
    if data:
        return data.strip()

    # Pass 4: upscale small QR images
    h, w = gray.shape[:2]
    if max(h, w) < 600:
        scaled = cv2.resize(gray, None, fx=2.0, fy=2.0, interpolation=cv2.INTER_CUBIC)
        data, _pts, _ = detector.detectAndDecode(scaled)
        if data:
            return data.strip()

    return None


SUSPICIOUS_UPI_KEYWORDS = [
    "refund", "cashback", "prize", "lottery", "winner", "reward", "kyc",
    "verify", "army", "olx", "police", "cbi", "customs", "fine", "penalty",
    "bonus", "gift", "claim", "free", "support", "helpline", "customer",
    "loan", "job", "salary", "advance", "deposit",
]

OFFICIAL_PSP_HANDLES = {
    "ybl", "ibl", "axl", "okaxis", "okhdfcbank", "okicici", "oksbi", "paytm",
    "upi", "apl", "barodampay", "kotak", "sbi", "hdfcbank", "icici", "axisbank",
    "indus", "pnb", "cnrb", "fbl", "jio", "pingpay", "airtel", "freecharge",
}


def analyze_qr_payload(payload: str) -> AssessmentOutput:
    """Analyze a decoded QR payload (UPI payment URI, HTTP URL, or plain text)."""
    stripped = payload.strip()
    lower = stripped.lower()

    # Case 1: URL QR code — delegate to phishing URL analyzer
    if lower.startswith(("http://", "https://", "www.")):
        url_res = get_risk_engine().assess_url(stripped)
        url_res.extracted_details["qr_payload_type"] = "url"
        url_res.extracted_details["qr_raw_payload"] = stripped[:500]
        return url_res

    # Case 2: UPI Payment URI (upi://pay?pa=...&pn=...&am=...&tn=...)
    if lower.startswith("upi://"):
        parsed = urlparse(stripped)
        params = parse_qs(parsed.query)
        upi_id = unquote(params.get("pa", [""])[0]).strip()
        payee_name = unquote(params.get("pn", [""])[0]).strip()
        amount_str = unquote(params.get("am", [""])[0]).strip()
        currency = unquote(params.get("cu", ["INR"])[0]).strip() or "INR"
        note = unquote(params.get("tn", [""])[0]).strip()
        merchant_code = unquote(params.get("mc", [""])[0]).strip()
        mode = unquote(params.get("mode", [""])[0]).strip()

        indicators: list[dict[str, Any]] = []
        risk_score = 12  # Base caution: scanning a valid QR does NOT prove payee legitimacy!

        indicators.append({
            "type": "upi_disclaimer",
            "name": "verify_payee_notice",
            "weight": 0.0,
            "severity": "low",
            "description_en": "A syntactically valid UPI QR code does NOT guarantee the payee is genuine. Always verify payee name & ID before paying.",
            "description_te": "సరైన UPI QR కోడ్ ఉన్నంత మాత్రాన చెల్లింపుదారు నిజమైనవారని అర్థం కాదు. చెల్లించే ముందు పేరు మరియు UPI IDని తనిఖీ చేయండి.",
        })

        # Validate UPI ID syntax
        if not upi_id or "@" not in upi_id:
            risk_score += 45
            indicators.append({
                "type": "upi_anomaly",
                "name": "invalid_upi_id",
                "weight": 45.0,
                "severity": "high",
                "description_en": "UPI ID ('pa' parameter) is missing or malformed.",
                "description_te": "UPI ID ('pa') లేదు లేదా తప్పు ఫార్మాట్‌లో ఉంది.",
            })
        else:
            local_part, handle = upi_id.rsplit("@", 1)
            handle_lower = handle.lower()
            if handle_lower not in OFFICIAL_PSP_HANDLES:
                risk_score += 18
                indicators.append({
                    "type": "upi_anomaly",
                    "name": "uncommon_psp_handle",
                    "weight": 18.0,
                    "severity": "medium",
                    "description_en": f"Uncommon UPI handle '@{handle}'. Double-check this payment provider before approving.",
                    "description_te": f"అసాధారణ UPI హ్యాండిల్ '@{handle}'. ఆమోదించే ముందు జాగ్రత్తగా తనిఖీ చేయండి.",
                })

            combined_text = f"{local_part} {payee_name} {note}".lower()
            matched_kws = [kw for kw in SUSPICIOUS_UPI_KEYWORDS if kw in combined_text]
            if matched_kws:
                kw_weight = min(44, 18 + 8 * len(matched_kws))
                risk_score += kw_weight
                indicators.append({
                    "type": "upi_fraud_keyword",
                    "name": "suspicious_upi_terms",
                    "weight": float(kw_weight),
                    "severity": "high",
                    "description_en": f"Payment details mention scam-associated terms: {', '.join(matched_kws[:5])}. Remember: NEVER enter UPI PIN to RECEIVE money!",
                    "description_te": f"చెల్లింపు వివరాలలో మోస సంకేత పదాలు ఉన్నాయి: {', '.join(matched_kws[:5])}. గుర్తుంచుకోండి: డబ్బు పొందడానికి ఎప్పుడూ UPI PIN నమోదు చేయవద్దు!",
                })

            # Numeric-only local part often indicates personal/disposable phone-based ID posing as merchant
            if re.fullmatch(r"\d{10,}", local_part) and any(
                w in (payee_name + " " + note).lower() for w in ("bank", "sbi", "hdfc", "customs", "police", "support", "official", "company")
            ):
                risk_score += 28
                indicators.append({
                    "type": "upi_impersonation",
                    "name": "personal_id_posing_as_org",
                    "weight": 28.0,
                    "severity": "high",
                    "description_en": "Personal phone-number UPI ID claims to represent an official organization.",
                    "description_te": "వ్యక్తిగత ఫోన్ నంబర్ UPI ID అధికారిక సంస్థ పేరుతో కనిపిస్తోంది.",
                })

        # Pre-filled amount check
        parsed_amount: Optional[float] = None
        if amount_str:
            try:
                parsed_amount = float(amount_str)
                if parsed_amount > 0:
                    risk_score += 14
                    indicators.append({
                        "type": "upi_amount",
                        "name": "prefilled_amount",
                        "weight": 14.0,
                        "severity": "medium",
                        "description_en": f"QR code pre-fills a payment amount of {currency} {parsed_amount:,.2f}. Scanning this DEBITS money from your account.",
                        "description_te": f"ఈ QR కోడ్‌లో {currency} {parsed_amount:,.2f} మొత్తం ముందే నింపబడి ఉంది. ఇది మీ ఖాతా నుండి డబ్బు కట్ చేస్తుంది.",
                    })
            except ValueError:
                risk_score += 18
                indicators.append({
                    "type": "upi_anomaly",
                    "name": "malformed_amount",
                    "weight": 18.0,
                    "severity": "medium",
                    "description_en": f"Malformed payment amount field: '{amount_str}'.",
                    "description_te": f"తప్పు పేమెంట్ మొత్తం ఫార్మాట్: '{amount_str}'.",
                })

        # No merchant code + suspicious note
        if not merchant_code and note and any(w in note.lower() for w in ("refund", "cashback", "prize", "receive", "advance", "credit")):
            risk_score += 22
            indicators.append({
                "type": "upi_anomaly",
                "name": "receive_money_trap",
                "weight": 22.0,
                "severity": "high",
                "description_en": "Transaction note suggests receiving money/refund, yet scanning a UPI QR ALWAYS sends money.",
                "description_te": "నోట్ డబ్బు/రీఫండ్ పొందుతున్నట్లు చూపిస్తోంది, కానీ UPI QR స్కాన్ చేయడం ఎప్పుడూ మీ ఖాతా నుండి డబ్బు పంపుతుంది.",
            })

        risk_score = int(max(0, min(100, risk_score)))
        risk_level = "HIGH" if risk_score >= 70 else ("MEDIUM" if risk_score >= 30 else "LOW")
        scam_category = "upi_qr_fraud" if risk_level in ("HIGH", "MEDIUM") else "legitimate"
        prediction_label = "fraud" if risk_level == "HIGH" else ("suspicious" if risk_level == "MEDIUM" else "legitimate")

        explanation_en = (
            f"UPI Payment QR decoded — Payee: {payee_name or 'Not specified'}, UPI ID: {upi_id or 'Missing'}"
            + (f", Amount: {currency} {parsed_amount:,.2f}" if parsed_amount else ", Amount: Open/Not set")
            + (f", Note: '{note}'" if note else "")
            + f". Risk Score: {risk_score}/100 ({risk_level}). "
            "Important: CyberShield AI never initiates payments, and a valid QR code does not verify payee authenticity."
        )
        explanation_te = (
            f"UPI పేమెంట్ QR వివరాల విశ్లేషణ — పేరు: {payee_name or 'పేర్కొనలేదు'}, UPI ID: {upi_id or 'లేదు'}"
            + (f", మొత్తం: {currency} {parsed_amount:,.2f}" if parsed_amount else ", మొత్తం: సెట్ చేయలేదు")
            + (f", గమనిక: '{note}'" if note else "")
            + f". రిస్క్ స్కోర్: {risk_score}/100 ({risk_level}). "
            "ముఖ్య గమనిక: డబ్బు అందుకోవడానికి ఎప్పుడూ QR కోడ్ స్కాన్ చేయవద్దు లేదా UPI PIN నమోదు చేయవద్దు."
        )

        rec = RECOMMENDATIONS[risk_level]
        return AssessmentOutput(
            risk_score=risk_score,
            risk_level=risk_level,
            prediction_label=prediction_label,
            scam_category=scam_category,
            model_confidence=0.80 if risk_score >= 70 or risk_score <= 20 else 0.60,
            model_name="UPI QR Heuristic & Pattern Analyzer v1.0.0",
            is_uncertain=(25 <= risk_score <= 45),
            indicators=indicators,
            explanation_en=explanation_en,
            explanation_te=explanation_te,
            recommendation_en=rec["en"],
            recommendation_te=rec["te"],
            inference_ms=1.5,
            extracted_details={
                "qr_payload_type": "upi",
                "qr_raw_payload": stripped[:500],
                "upi_id": upi_id,
                "payee_name": payee_name or None,
                "amount": parsed_amount,
                "currency": currency,
                "note": note or None,
                "merchant_code": merchant_code or None,
                "mode": mode or None,
                "payment_initiated": False,
            },
        )

    # Case 3: Plain text QR payload — run through SMS fraud analyzer
    txt_res = get_risk_engine().assess_sms(stripped)
    txt_res.extracted_details["qr_payload_type"] = "text"
    txt_res.extracted_details["qr_raw_payload"] = stripped[:500]
    return txt_res
