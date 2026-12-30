"""Settings, Trusted Contacts (Family Alert), and Notifications APIs."""

from __future__ import annotations

import logging
import smtplib
from datetime import datetime, timezone
from email.message import EmailMessage

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.config import get_settings
from app.db.session import get_db
from app.models.entities import (
    DetectionResult,
    Notification,
    ScanRecord,
    TrustedContact,
    User,
    UserSetting,
)
from app.schemas.api_schemas import (
    FamilyAlertTriggerRequest,
    MessageResponse,
    SettingsResponse,
    SettingsUpdateRequest,
    TrustedContactCreateRequest,
    TrustedContactResponse,
)

logger = logging.getLogger("cybershield.settings")
router = APIRouter(tags=["Settings & Family Alert"])

SMS_BROWSER_DISCLAIMER = (
    "Important: Standard web browsers cannot directly read your SMS inbox. "
    "This toggle controls your SMS scanning preference within CyberShield AI; "
    "messages are analyzed only when you manually paste text or upload a screenshot."
)


def _ensure_settings(db: Session, user: User) -> UserSetting:
    s = user.settings
    if s is None:
        s = UserSetting(user_id=user.id, language="en", theme="dark")
        db.add(s)
        db.commit()
        db.refresh(s)
    return s


@router.get("/settings", response_model=SettingsResponse)
def get_user_settings(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    cfg = get_settings()
    s = _ensure_settings(db, current_user)
    return SettingsResponse(
        language=s.language,
        sms_scanning_enabled=s.sms_scanning_enabled,
        high_risk_alerts=s.high_risk_alerts,
        weekly_summary=s.weekly_summary,
        family_alert_enabled=s.family_alert_enabled,
        data_retention_enabled=s.data_retention_enabled,
        theme=s.theme,
        sms_disclaimer=SMS_BROWSER_DISCLAIMER,
        external_notifications={
            "smtp_email_configured": cfg.smtp_configured,
            "twilio_sms_configured": cfg.twilio_configured,
        },
    )


@router.put("/settings", response_model=SettingsResponse)
def update_user_settings(
    payload: SettingsUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    cfg = get_settings()
    s = _ensure_settings(db, current_user)
    for field_name in (
        "language",
        "sms_scanning_enabled",
        "high_risk_alerts",
        "weekly_summary",
        "family_alert_enabled",
        "data_retention_enabled",
        "theme",
    ):
        val = getattr(payload, field_name)
        if val is not None:
            setattr(s, field_name, val)
    if payload.language is not None and current_user.profile:
        current_user.profile.preferred_language = payload.language
    db.commit()
    db.refresh(s)
    return SettingsResponse(
        language=s.language,
        sms_scanning_enabled=s.sms_scanning_enabled,
        high_risk_alerts=s.high_risk_alerts,
        weekly_summary=s.weekly_summary,
        family_alert_enabled=s.family_alert_enabled,
        data_retention_enabled=s.data_retention_enabled,
        theme=s.theme,
        sms_disclaimer=SMS_BROWSER_DISCLAIMER,
        external_notifications={
            "smtp_email_configured": cfg.smtp_configured,
            "twilio_sms_configured": cfg.twilio_configured,
        },
    )


# ---------- Trusted Contacts / Family Alert ----------
@router.get("/family/contacts", response_model=list[TrustedContactResponse])
def list_trusted_contacts(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return (
        db.query(TrustedContact)
        .filter(TrustedContact.user_id == current_user.id)
        .order_by(desc(TrustedContact.created_at))
        .all()
    )


@router.post("/family/contacts", response_model=TrustedContactResponse, status_code=status.HTTP_201_CREATED)
def add_trusted_contact(
    payload: TrustedContactCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not payload.email and not payload.phone:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please provide at least an email address or phone number for your trusted contact.",
        )
    if not payload.consent_given:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Explicit consent confirmation is required before adding a trusted contact.",
        )
    contact = TrustedContact(
        user_id=current_user.id,
        name=payload.name.strip(),
        relationship_label=payload.relationship_label.strip(),
        email=payload.email.lower().strip() if payload.email else None,
        phone=payload.phone.strip() if payload.phone else None,
        consent_given=True,
        consent_at=datetime.now(timezone.utc),
        is_active=True,
    )
    db.add(contact)
    db.commit()
    db.refresh(contact)
    return contact


@router.delete("/family/contacts/{contact_id}", response_model=MessageResponse)
def delete_trusted_contact(
    contact_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    contact = db.query(TrustedContact).filter(
        TrustedContact.id == contact_id, TrustedContact.user_id == current_user.id
    ).first()
    if not contact:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Trusted contact not found.")
    db.delete(contact)
    db.commit()
    return MessageResponse(message="Trusted contact removed.")


@router.post("/family/alert")
def send_family_alert(
    payload: FamilyAlertTriggerRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    cfg = get_settings()
    settings_row = _ensure_settings(db, current_user)
    if not settings_row.family_alert_enabled:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Family Alert is currently disabled. Enable it in Settings first.",
        )

    contact = db.query(TrustedContact).filter(
        TrustedContact.id == payload.contact_id,
        TrustedContact.user_id == current_user.id,
        TrustedContact.is_active.is_(True),
    ).first()
    if not contact:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Trusted contact not found.")
    if not contact.consent_given:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Trusted contact consent has not been granted.")

    # Do NOT expose raw sensitive scan contents — send high-level risk alert only!
    risk_summary = "a suspicious message/link"
    if payload.scan_id is not None:
        scan = db.query(ScanRecord).filter(
            ScanRecord.id == payload.scan_id, ScanRecord.user_id == current_user.id
        ).first()
        if scan:
            det = db.query(DetectionResult).filter(DetectionResult.scan_id == scan.id).first()
            if det:
                risk_summary = f"a {det.risk_level}-risk {scan.scan_type.upper()} alert (score {det.risk_score}/100, category: {det.scam_category})"

    user_name = current_user.profile.full_name if current_user.profile else "Your family member"
    alert_body = (
        f"CyberShield AI Family Alert: {user_name} requested to notify you about {risk_summary}. "
        f"{('Note: ' + payload.note.strip() + ' ') if payload.note else ''}"
        "Please check in with them before any money transfer or OTP sharing occurs. "
        "For cyber fraud in India, call 1930 or visit https://cybercrime.gov.in/."
    )

    delivery_channel = "in_app"
    delivery_status = "delivered"
    external_notice = (
        "In-app alert recorded. External email/SMS providers are not configured "
        "(set SMTP_* or TWILIO_* environment variables to enable live delivery)."
    )

    # Attempt SMTP email if configured and contact has email
    if cfg.smtp_configured and contact.email:
        try:
            msg = EmailMessage()
            msg["Subject"] = f"CyberShield AI Family Alert from {user_name}"
            msg["From"] = cfg.SMTP_FROM_EMAIL
            msg["To"] = contact.email
            msg.set_content(alert_body)
            with smtplib.SMTP(cfg.SMTP_HOST, cfg.SMTP_PORT, timeout=10) as server:
                server.starttls()
                server.login(cfg.SMTP_USER, cfg.SMTP_PASSWORD)
                server.send_message(msg)
            delivery_channel = "email"
            delivery_status = "delivered"
            external_notice = f"Email alert sent to {contact.email}."
        except Exception as exc:
            logger.warning("Failed to send family alert email: %s", exc)
            delivery_status = "queued_no_provider"
            external_notice = "Recorded in-app; external email dispatch failed."

    notif = Notification(
        user_id=current_user.id,
        contact_id=contact.id,
        notification_type="family_alert",
        title=f"Family Alert sent for {contact.name}",
        message=alert_body,
        channel=delivery_channel,
        delivery_status=delivery_status,
    )
    db.add(notif)
    db.commit()
    db.refresh(notif)
    return {
        "notification_id": notif.id,
        "contact_name": contact.name,
        "channel": delivery_channel,
        "delivery_status": delivery_status,
        "notice": external_notice,
        "message": alert_body,
    }


# ---------- Notifications ----------
@router.get("/notifications")
def list_notifications(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(Notification)
        .filter(Notification.user_id == current_user.id)
        .order_by(desc(Notification.created_at))
        .limit(40)
        .all()
    )
    return {
        "items": [
            {
                "id": n.id,
                "notification_type": n.notification_type,
                "title": n.title,
                "message": n.message,
                "channel": n.channel,
                "delivery_status": n.delivery_status,
                "is_read": n.is_read,
                "created_at": n.created_at.isoformat(),
            }
            for n in rows
        ],
        "unread_count": sum(1 for n in rows if not n.is_read),
    }


@router.post("/notifications/{notif_id}/read", response_model=MessageResponse)
def mark_notification_read(
    notif_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    notif = db.query(Notification).filter(
        Notification.id == notif_id, Notification.user_id == current_user.id
    ).first()
    if not notif:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Notification not found.")
    notif.is_read = True
    db.commit()
    return MessageResponse(message="Notification marked as read.")
