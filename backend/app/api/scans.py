"""Scanning (SMS, URL, Screenshot OCR, UPI QR), Dashboard, Scam Guides, and History APIs."""

from __future__ import annotations

import math
import re
from datetime import datetime, timezone
from typing import Any, Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile, status
from sqlalchemy import desc, func, or_
from sqlalchemy.orm import Session, joinedload

from app.api.deps import check_scan_rate_limit, get_current_user
from app.core.config import get_settings
from app.core.security import validate_image_upload
from app.db.session import get_db
from app.models.entities import (
    DetectionResult,
    IncidentReport,
    ModelVersion,
    Notification,
    ScanRecord,
    User,
)
from app.schemas.api_schemas import (
    DashboardResponse,
    HistoryListResponse,
    MessageResponse,
    ScanResultResponse,
    SMSScanRequest,
    URLScanRequest,
)
from app.services.media_scanner import (
    analyze_qr_payload,
    decode_qr_from_image,
    extract_text_from_image,
)
from app.services.risk_engine import AssessmentOutput, get_risk_engine
from app.services.scam_content import CATEGORY_LABELS, SAFETY_TIPS, SCAM_GUIDES
from ml.feature_extractors import redact_sensitive_text

router = APIRouter(tags=["Scanning & History"])

DISCLAIMER_EN = (
    "AI predictions are probabilistic indicators and cannot guarantee detection of every fraud. "
    "Always verify unfamiliar requests independently."
)
DISCLAIMER_TE = (
    "AI అంచనాలు సంభావ్యత ఆధారితమైనవి మరియు ప్రతి మోసాన్ని గుర్తిస్తాయని హామీ ఇవ్వలేవు. "
    "తెలియని అభ్యర్థనలను ఎల్లప్పుడూ స్వయంగా తనిఖీ చేయండి."
)


def _get_user_lang(user: User, override_lang: Optional[str] = None) -> str:
    if override_lang in ("en", "te"):
        return override_lang
    if user.settings and user.settings.language in ("en", "te"):
        return user.settings.language
    if user.profile and user.profile.preferred_language in ("en", "te"):
        return user.profile.preferred_language
    return "en"


def _persist_scan(
    db: Session,
    user: User,
    scan_type: str,
    input_summary: str,
    assessment: AssessmentOutput,
    extracted_text: Optional[str] = None,
    source_meta: Optional[dict[str, Any]] = None,
    model_type_key: Optional[str] = None,
) -> tuple[Optional[int], bool, datetime]:
    now = datetime.now(timezone.utc)
    retain = user.settings.data_retention_enabled if user.settings else True
    if not retain:
        return None, False, now

    mv = None
    if model_type_key:
        mv = db.query(ModelVersion).filter(
            ModelVersion.model_type == model_type_key,
            ModelVersion.is_active.is_(True),
        ).order_by(desc(ModelVersion.id)).first()

    redacted_summary = redact_sensitive_text(input_summary)[:295]
    redacted_extracted = redact_sensitive_text(extracted_text)[:3500] if extracted_text else None

    scan = ScanRecord(
        user_id=user.id,
        scan_type=scan_type,
        input_summary=redacted_summary,
        extracted_text=redacted_extracted,
        source_meta=source_meta or {},
        created_at=now,
    )
    db.add(scan)
    db.flush()

    det = DetectionResult(
        scan_id=scan.id,
        user_id=user.id,
        model_version_id=mv.id if mv else None,
        risk_score=assessment.risk_score,
        risk_level=assessment.risk_level,
        prediction_label=assessment.prediction_label,
        scam_category=assessment.scam_category,
        model_confidence=assessment.model_confidence,
        model_name=assessment.model_name,
        is_uncertain=assessment.is_uncertain,
        indicators=assessment.indicators,
        explanation_en=assessment.explanation_en,
        explanation_te=assessment.explanation_te,
        recommendation_en=assessment.recommendation_en,
        recommendation_te=assessment.recommendation_te,
        inference_ms=assessment.inference_ms,
        created_at=now,
    )
    db.add(det)

    # Create in-app high-risk alert notification if enabled
    alerts_enabled = user.settings.high_risk_alerts if user.settings else True
    if assessment.risk_level == "HIGH" and alerts_enabled:
        cat_label = CATEGORY_LABELS.get(assessment.scam_category, {}).get("en", assessment.scam_category)
        db.add(Notification(
            user_id=user.id,
            notification_type="high_risk_alert",
            title=f"High-Risk Alert: {cat_label}",
            message=f"Your {scan_type.upper()} scan scored {assessment.risk_score}/100 (HIGH risk). Do not share OTP/PIN or click embedded links.",
            channel="in_app",
            delivery_status="delivered",
        ))

    db.commit()
    return scan.id, True, now


def _build_response(
    scan_id: Optional[int],
    scan_type: str,
    input_summary: str,
    extracted_text: Optional[str],
    assessment: AssessmentOutput,
    lang: str,
    saved: bool,
    created_at: datetime,
) -> ScanResultResponse:
    cat_labels = CATEGORY_LABELS.get(assessment.scam_category, {"en": assessment.scam_category, "te": assessment.scam_category})
    return ScanResultResponse(
        scan_id=scan_id,
        scan_type=scan_type,
        input_summary=redact_sensitive_text(input_summary)[:295],
        extracted_text=redact_sensitive_text(extracted_text)[:3500] if extracted_text else None,
        risk_score=assessment.risk_score,
        risk_level=assessment.risk_level,
        prediction_label=assessment.prediction_label,
        scam_category=assessment.scam_category,
        scam_category_label_en=cat_labels["en"],
        scam_category_label_te=cat_labels["te"],
        model_confidence=assessment.model_confidence,
        model_name=assessment.model_name,
        is_uncertain=assessment.is_uncertain,
        language=lang,
        explanation=assessment.explanation_te if lang == "te" else assessment.explanation_en,
        explanation_en=assessment.explanation_en,
        explanation_te=assessment.explanation_te,
        recommendation=assessment.recommendation_te if lang == "te" else assessment.recommendation_en,
        recommendation_en=assessment.recommendation_en,
        recommendation_te=assessment.recommendation_te,
        indicators=assessment.indicators,
        suspicious_keywords=assessment.suspicious_keywords,
        extracted_details=assessment.extracted_details,
        disclaimer=DISCLAIMER_TE if lang == "te" else DISCLAIMER_EN,
        inference_ms=assessment.inference_ms,
        saved_to_history=saved,
        created_at=created_at,
    )


@router.post("/scan/sms", response_model=ScanResultResponse)
def scan_sms(
    payload: SMSScanRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    _rl: None = Depends(check_scan_rate_limit),
):
    lang = _get_user_lang(current_user, payload.language)
    engine = get_risk_engine()
    assessment = engine.assess_sms(payload.message)
    summary = payload.message.strip()[:140]
    scan_id, saved, ts = _persist_scan(
        db=db,
        user=current_user,
        scan_type="sms",
        input_summary=summary,
        assessment=assessment,
        extracted_text=payload.message.strip(),
        source_meta={"length": len(payload.message)},
        model_type_key="sms_fraud",
    )
    return _build_response(scan_id, "sms", summary, None, assessment, lang, saved, ts)


@router.post("/scan/url", response_model=ScanResultResponse)
def scan_url(
    payload: URLScanRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    _rl: None = Depends(check_scan_rate_limit),
):
    lang = _get_user_lang(current_user, payload.language)
    engine = get_risk_engine()
    assessment = engine.assess_url(payload.url)
    summary = payload.url.strip()[:180]
    scan_id, saved, ts = _persist_scan(
        db=db,
        user=current_user,
        scan_type="url",
        input_summary=summary,
        assessment=assessment,
        extracted_text=payload.url.strip(),
        source_meta={"hostname": assessment.extracted_details.get("hostname"), "url_fetched": False},
        model_type_key="phishing_url",
    )
    return _build_response(scan_id, "url", summary, None, assessment, lang, saved, ts)


@router.post("/scan/image", response_model=ScanResultResponse)
async def scan_image(
    file: UploadFile = File(...),
    language: Optional[str] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    _rl: None = Depends(check_scan_rate_limit),
):
    settings = get_settings()
    data = await file.read()
    ok, err = validate_image_upload(file.filename or "", file.content_type or "", data, settings.max_upload_bytes)
    if not ok:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=err)

    lang = _get_user_lang(current_user, language)
    try:
        extracted_text, ocr_conf = extract_text_from_image(data)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Could not process uploaded image for OCR: {exc}",
        )

    if not extracted_text or len(extracted_text.strip()) < 3:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="No readable text was detected in the uploaded screenshot. Please upload a clearer JPG/PNG image.",
        )

    engine = get_risk_engine()
    assessment = engine.assess_sms(extracted_text)
    assessment.extracted_details["ocr_confidence"] = ocr_conf
    assessment.extracted_details["image_retained"] = False
    summary = f"[Screenshot] {extracted_text.replace(chr(10), ' ')[:120]}"

    scan_id, saved, ts = _persist_scan(
        db=db,
        user=current_user,
        scan_type="image",
        input_summary=summary,
        assessment=assessment,
        extracted_text=extracted_text,
        source_meta={"ocr_confidence": ocr_conf, "image_retained": False},
        model_type_key="sms_fraud",
    )
    return _build_response(scan_id, "image", summary, extracted_text, assessment, lang, saved, ts)


@router.post("/scan/qr", response_model=ScanResultResponse)
async def scan_qr(
    file: UploadFile = File(...),
    language: Optional[str] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    _rl: None = Depends(check_scan_rate_limit),
):
    settings = get_settings()
    data = await file.read()
    ok, err = validate_image_upload(file.filename or "", file.content_type or "", data, settings.max_upload_bytes)
    if not ok:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=err)

    lang = _get_user_lang(current_user, language)
    try:
        qr_payload = decode_qr_from_image(data)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Could not decode QR image: {exc}",
        )

    if not qr_payload:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="No valid QR code found in the uploaded image. Try cropping closer to the QR code with good lighting.",
        )

    assessment = analyze_qr_payload(qr_payload)
    assessment.extracted_details["image_retained"] = False
    summary = f"[QR] {qr_payload[:130]}"

    scan_id, saved, ts = _persist_scan(
        db=db,
        user=current_user,
        scan_type="qr",
        input_summary=summary,
        assessment=assessment,
        extracted_text=qr_payload,
        source_meta={
            "qr_payload_type": assessment.extracted_details.get("qr_payload_type"),
            "upi_id": assessment.extracted_details.get("upi_id"),
            "payee_name": assessment.extracted_details.get("payee_name"),
            "amount": assessment.extracted_details.get("amount"),
            "image_retained": False,
        },
        model_type_key="phishing_url" if assessment.extracted_details.get("qr_payload_type") == "url" else None,
    )
    return _build_response(scan_id, "qr", summary, qr_payload, assessment, lang, saved, ts)


_URL_LIKE_RE = re.compile(
    r"^(?:https?://\S+|www\.\S+|[a-zA-Z0-9-]+(?:\.[a-zA-Z0-9-]+)+(?:/\S*)?)$",
    re.IGNORECASE,
)


@router.post("/scan/smart")
async def scan_smart(
    text: Optional[str] = Form(default=None),
    hint_type: str = Form(default="auto"),
    language: Optional[str] = Form(default=None),
    file: Optional[UploadFile] = File(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    _rl: None = Depends(check_scan_rate_limit),
):
    """Unified 'ONE BIG CHECK BUTTON' endpoint.

    Automatically routes input to QR decoder, Screenshot OCR, URL phishing model,
    or SMS fraud model. If text input is ambiguous, returns an explicit request
    for the user to choose SMS or URL rather than guessing blindly.
    """
    lang = _get_user_lang(current_user, language)
    engine = get_risk_engine()
    hint = (hint_type or "auto").lower().strip()

    # Case A: Image upload -> try QR first (unless user explicitly hinted 'image'), else OCR
    if file is not None and file.filename:
        settings = get_settings()
        data = await file.read()
        ok, err = validate_image_upload(file.filename or "", file.content_type or "", data, settings.max_upload_bytes)
        if not ok:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=err)

        if hint != "image":
            try:
                qr_payload = decode_qr_from_image(data)
            except Exception:
                qr_payload = None
            if qr_payload:
                assessment = analyze_qr_payload(qr_payload)
                assessment.extracted_details["image_retained"] = False
                assessment.extracted_details["detected_input_type"] = "qr"
                summary = f"[QR] {qr_payload[:130]}"
                scan_id, saved, ts = _persist_scan(
                    db=db,
                    user=current_user,
                    scan_type="qr",
                    input_summary=summary,
                    assessment=assessment,
                    extracted_text=qr_payload,
                    source_meta={"detected_input_type": "qr", "image_retained": False},
                    model_type_key="phishing_url" if assessment.extracted_details.get("qr_payload_type") == "url" else None,
                )
                resp = _build_response(scan_id, "qr", summary, qr_payload, assessment, lang, saved, ts).model_dump()
                resp["detected_input_type"] = "qr"
                resp["ambiguous"] = False
                return resp
            if hint == "qr":
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail="No QR code found in this image. Please upload a clear QR code picture.",
                )

        # Fall back to OCR screenshot reading
        try:
            extracted_text, ocr_conf = extract_text_from_image(data)
        except Exception as exc:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=f"Could not read image text: {exc}")
        if not extracted_text or len(extracted_text.strip()) < 3:
            return {
                "ambiguous": True,
                "detected_input_type": "unknown_image",
                "options": ["image", "qr"],
                "message_en": "We could not find a QR code or readable text in this picture. Please upload a clearer photo or pick what type it is.",
                "message_te": "ఈ చిత్రంలో QR కోడ్ లేదా చదవగల టెక్స్ట్ కనిపించలేదు. దయచేసి స్పష్టమైన ఫోటోను అప్‌లోడ్ చేయండి లేదా రకాన్ని ఎంచుకోండి.",
            }
        assessment = engine.assess_sms(extracted_text)
        assessment.extracted_details["ocr_confidence"] = ocr_conf
        assessment.extracted_details["image_retained"] = False
        assessment.extracted_details["detected_input_type"] = "image"
        summary = f"[Screenshot] {extracted_text.replace(chr(10), ' ')[:120]}"
        scan_id, saved, ts = _persist_scan(
            db=db,
            user=current_user,
            scan_type="image",
            input_summary=summary,
            assessment=assessment,
            extracted_text=extracted_text,
            source_meta={"ocr_confidence": ocr_conf, "detected_input_type": "image", "image_retained": False},
            model_type_key="sms_fraud",
        )
        resp = _build_response(scan_id, "image", summary, extracted_text, assessment, lang, saved, ts).model_dump()
        resp["detected_input_type"] = "image"
        resp["ambiguous"] = False
        return resp

    # Case B: Text input -> URL vs SMS vs ambiguous
    cleaned_text = (text or "").strip()
    if len(cleaned_text) < 3:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please paste a suspicious message, website link, or upload a screenshot/QR image.",
        )

    if hint == "url":
        detected = "url"
    elif hint == "sms":
        detected = "sms"
    elif _URL_LIKE_RE.match(cleaned_text) and " " not in cleaned_text:
        detected = "url"
    elif len(cleaned_text.split()) <= 2 and "." in cleaned_text and " " in cleaned_text:
        return {
            "ambiguous": True,
            "detected_input_type": "ambiguous",
            "options": ["sms", "url"],
            "message_en": "Is this a website link or a text message? Please choose one button below.",
            "message_te": "ఇది వెబ్‌సైట్ లింకా లేక టెక్స్ట్ సందేశమా? దయచేసి క్రింది వాటిలో ఒకదాన్ని ఎంచుకోండి.",
        }
    else:
        detected = "sms"

    if detected == "url":
        assessment = engine.assess_url(cleaned_text)
        summary = cleaned_text[:180]
        scan_id, saved, ts = _persist_scan(
            db=db,
            user=current_user,
            scan_type="url",
            input_summary=summary,
            assessment=assessment,
            extracted_text=cleaned_text,
            source_meta={"hostname": assessment.extracted_details.get("hostname"), "url_fetched": False, "smart_route": True},
            model_type_key="phishing_url",
        )
        resp = _build_response(scan_id, "url", summary, None, assessment, lang, saved, ts).model_dump()
        resp["detected_input_type"] = "url"
        resp["ambiguous"] = False
        return resp

    assessment = engine.assess_sms(cleaned_text)
    summary = cleaned_text[:140]
    scan_id, saved, ts = _persist_scan(
        db=db,
        user=current_user,
        scan_type="sms",
        input_summary=summary,
        assessment=assessment,
        extracted_text=cleaned_text,
        source_meta={"length": len(cleaned_text), "smart_route": True},
        model_type_key="sms_fraud",
    )
    resp = _build_response(scan_id, "sms", summary, None, assessment, lang, saved, ts).model_dump()
    resp["detected_input_type"] = "sms"
    resp["ambiguous"] = False
    return resp


@router.get("/dashboard", response_model=DashboardResponse)
def get_dashboard(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    lang = _get_user_lang(current_user)
    total_scans = db.query(func.count(ScanRecord.id)).filter(ScanRecord.user_id == current_user.id).scalar() or 0
    high_alerts = db.query(func.count(DetectionResult.id)).filter(
        DetectionResult.user_id == current_user.id, DetectionResult.risk_level == "HIGH"
    ).scalar() or 0
    med_alerts = db.query(func.count(DetectionResult.id)).filter(
        DetectionResult.user_id == current_user.id, DetectionResult.risk_level == "MEDIUM"
    ).scalar() or 0
    low_scans = db.query(func.count(DetectionResult.id)).filter(
        DetectionResult.user_id == current_user.id, DetectionResult.risk_level == "LOW"
    ).scalar() or 0
    reports_drafted = db.query(func.count(IncidentReport.id)).filter(
        IncidentReport.user_id == current_user.id
    ).scalar() or 0
    unread_notifs = db.query(func.count(Notification.id)).filter(
        Notification.user_id == current_user.id, Notification.is_read.is_(False)
    ).scalar() or 0

    recent_rows = (
        db.query(ScanRecord)
        .options(joinedload(ScanRecord.result))
        .filter(ScanRecord.user_id == current_user.id)
        .order_by(desc(ScanRecord.created_at))
        .limit(6)
        .all()
    )

    recent_scans = []
    for s in recent_rows:
        r = s.result
        if not r:
            continue
        cat_lbl = CATEGORY_LABELS.get(r.scam_category, {"en": r.scam_category, "te": r.scam_category})
        recent_scans.append({
            "id": s.id,
            "scan_type": s.scan_type,
            "input_summary": s.input_summary,
            "risk_score": r.risk_score,
            "risk_level": r.risk_level,
            "scam_category": r.scam_category,
            "scam_category_label": cat_lbl[lang],
            "reason": r.explanation_te if lang == "te" else r.explanation_en,
            "created_at": s.created_at.isoformat(),
        })

    cat_rows = (
        db.query(DetectionResult.scam_category, func.count(DetectionResult.id))
        .filter(DetectionResult.user_id == current_user.id)
        .group_by(DetectionResult.scam_category)
        .all()
    )
    scam_categories_summary = [
        {
            "category": cat,
            "label": CATEGORY_LABELS.get(cat, {"en": cat, "te": cat})[lang],
            "count": count,
        }
        for cat, count in cat_rows
    ]

    status_label = "Protected"
    if high_alerts >= 3:
        status_label = "Elevated Alert"
    elif high_alerts >= 1:
        status_label = "Active Monitoring"

    return DashboardResponse(
        greeting_name=current_user.profile.full_name if current_user.profile else current_user.email.split("@")[0],
        protection_status=status_label,
        total_scans=total_scans,
        high_risk_alerts=high_alerts,
        medium_risk_alerts=med_alerts,
        low_risk_scans=low_scans,
        reports_drafted=reports_drafted,
        unread_notifications=unread_notifs,
        recent_scans=recent_scans,
        safety_tips=SAFETY_TIPS,
        scam_categories_summary=scam_categories_summary,
    )


@router.get("/scam-guides")
def get_scam_guides():
    """Public educational scam-type guides in both English and Telugu."""
    return {"guides": SCAM_GUIDES, "safety_tips": SAFETY_TIPS}


def _serialize_history_item(s: ScanRecord, lang: str) -> dict[str, Any]:
    r = s.result
    cat_lbl = CATEGORY_LABELS.get(r.scam_category, {"en": r.scam_category, "te": r.scam_category}) if r else {"en": "", "te": ""}
    return {
        "id": s.id,
        "scan_type": s.scan_type,
        "input_summary": s.input_summary,
        "extracted_text": s.extracted_text,
        "source_meta": s.source_meta or {},
        "risk_score": r.risk_score if r else 0,
        "risk_level": r.risk_level if r else "LOW",
        "prediction_label": r.prediction_label if r else "legitimate",
        "scam_category": r.scam_category if r else "legitimate",
        "scam_category_label_en": cat_lbl["en"],
        "scam_category_label_te": cat_lbl["te"],
        "model_confidence": r.model_confidence if r else 0.0,
        "model_name": r.model_name if r else "",
        "is_uncertain": r.is_uncertain if r else False,
        "indicators": r.indicators if r else [],
        "explanation": (r.explanation_te if lang == "te" else r.explanation_en) if r else "",
        "explanation_en": r.explanation_en if r else "",
        "explanation_te": r.explanation_te if r else "",
        "recommendation": (r.recommendation_te if lang == "te" else r.recommendation_en) if r else "",
        "recommendation_en": r.recommendation_en if r else "",
        "recommendation_te": r.recommendation_te if r else "",
        "inference_ms": r.inference_ms if r else 0.0,
        "created_at": s.created_at.isoformat(),
    }


@router.get("/history", response_model=HistoryListResponse)
def list_history(
    search: Optional[str] = Query(default=None, max_length=120),
    risk_level: Optional[str] = Query(default=None),
    scan_type: Optional[str] = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=50),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    lang = _get_user_lang(current_user)
    query = (
        db.query(ScanRecord)
        .join(DetectionResult, DetectionResult.scan_id == ScanRecord.id)
        .options(joinedload(ScanRecord.result))
        .filter(ScanRecord.user_id == current_user.id)
    )
    if search:
        term = f"%{search.strip()}%"
        query = query.filter(
            or_(
                ScanRecord.input_summary.ilike(term),
                DetectionResult.scam_category.ilike(term),
                DetectionResult.explanation_en.ilike(term),
            )
        )
    if risk_level and risk_level.upper() in ("LOW", "MEDIUM", "HIGH"):
        query = query.filter(DetectionResult.risk_level == risk_level.upper())
    if scan_type and scan_type.lower() in ("sms", "url", "image", "qr"):
        query = query.filter(ScanRecord.scan_type == scan_type.lower())

    total = query.count()
    items = (
        query.order_by(desc(ScanRecord.created_at))
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    total_pages = max(1, math.ceil(total / page_size))
    return HistoryListResponse(
        items=[_serialize_history_item(i, lang) for i in items],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


@router.get("/history/{scan_id}")
def get_history_item(
    scan_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    lang = _get_user_lang(current_user)
    scan = (
        db.query(ScanRecord)
        .options(joinedload(ScanRecord.result))
        .filter(ScanRecord.id == scan_id, ScanRecord.user_id == current_user.id)
        .first()
    )
    if not scan:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Scan record not found.")
    return _serialize_history_item(scan, lang)


@router.delete("/history/{scan_id}", response_model=MessageResponse)
def delete_history_item(
    scan_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    scan = db.query(ScanRecord).filter(ScanRecord.id == scan_id, ScanRecord.user_id == current_user.id).first()
    if not scan:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Scan record not found.")
    db.delete(scan)
    db.commit()
    return MessageResponse(message="Scan record deleted.")


@router.delete("/history", response_model=MessageResponse)
def clear_all_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    db.query(ScanRecord).filter(ScanRecord.user_id == current_user.id).delete()
    db.commit()
    return MessageResponse(message="All scan history cleared.")
