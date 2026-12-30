"""Incident Reports ('I've Been Scammed' mode) API."""

from __future__ import annotations

import secrets
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.entities import IncidentReport, ScanRecord, User
from app.schemas.api_schemas import (
    IncidentReportCreateRequest,
    IncidentReportResponse,
    IncidentReportUpdateRequest,
    MessageResponse,
)
from app.services.scam_content import CATEGORY_LABELS
from ml.feature_extractors import redact_sensitive_text

router = APIRouter(prefix="/reports", tags=["Incident Reports"])


def _build_summaries(payload: IncidentReportCreateRequest, ref_code: str) -> tuple[str, str]:
    cat_en = CATEGORY_LABELS.get(payload.category, {"en": payload.category.replace("_", " ").title()})["en"]
    cat_te = CATEGORY_LABELS.get(payload.category, {"te": payload.category})["te"]
    loss_str = (
        f"{payload.currency} {payload.financial_loss_amount:,.2f}"
        if payload.financial_loss_amount and payload.financial_loss_amount > 0
        else "None reported / Not applicable"
    )
    loss_str_te = (
        f"{payload.currency} {payload.financial_loss_amount:,.2f}"
        if payload.financial_loss_amount and payload.financial_loss_amount > 0
        else "నష్టం నమోదు కాలేదు"
    )
    clean_desc = redact_sensitive_text(payload.description.strip())
    clean_contact = redact_sensitive_text(payload.suspected_contact or "Not provided")

    summary_en = (
        f"CYBERSHIELD AI — INCIDENT SUMMARY DRAFT\n"
        f"Reference Code: {ref_code}\n"
        f"Generated: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}\n"
        f"-----------------------------------------------------\n"
        f"Incident Category : {cat_en}\n"
        f"Incident Date     : {payload.incident_date or 'Not specified'}\n"
        f"Channel           : {payload.channel}\n"
        f"Suspected Contact : {clean_contact}\n"
        f"Financial Loss    : {loss_str}\n\n"
        f"Description:\n{clean_desc}\n\n"
        f"OFFICIAL REPORTING CHECKLIST (INDIA):\n"
        f"1. Call the National Cybercrime Helpline immediately: 1930\n"
        f"2. File your official complaint online: https://cybercrime.gov.in/\n"
        f"3. Contact your bank immediately to freeze compromised cards/UPI/accounts.\n"
        f"4. Preserve screenshots, SMS headers, transaction UTR numbers, and URLs.\n\n"
        f"IMPORTANT: CyberShield AI prepares this draft only. It does NOT submit an official police complaint."
    )

    summary_te = (
        f"CYBERSHIELD AI — సంఘటన నివేదిక ముసాయిదా\n"
        f"రిఫరెన్స్ కోడ్: {ref_code}\n"
        f"తయారు చేసిన తేదీ: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}\n"
        f"-----------------------------------------------------\n"
        f"మోసం వర్గం       : {cat_te}\n"
        f"సంఘటన తేదీ       : {payload.incident_date or 'పేర్కొనలేదు'}\n"
        f"మాధ్యమం (Channel) : {payload.channel}\n"
        f"అనుమానిత నంబర్/URL: {clean_contact}\n"
        f"ఆర్థిక నష్టం      : {loss_str_te}\n\n"
        f"వివరణ:\n{clean_desc}\n\n"
        f"అధికారిక ఫిర్యాదు సూచనలు (భారతదేశం):\n"
        f"1. వెంటనే జాతీయ సైబర్ క్రైమ్ హెల్ప్‌లైన్ 1930కు కాల్ చేయండి.\n"
        f"2. ఆన్‌లైన్‌లో ఫిర్యాదు నమోదు చేయండి: https://cybercrime.gov.in/\n"
        f"3. మీ బ్యాంకును సంప్రదించి కార్డు/UPI/ఖాతాను తక్షణమే ఫ్రీజ్ చేయించండి.\n"
        f"4. స్క్రీన్‌షాట్‌లు, SMS వివరాలు, లావాదేవీ UTR నంబర్లను భద్రపరచండి.\n\n"
        f"ముఖ్య గమనిక: ఈ యాప్ ముసాయిదాను మాత్రమే సిద్ధం చేస్తుంది; ఇది పోలీసు ఫిర్యాదును నేరుగా నమోదు చేయదు."
    )
    return summary_en, summary_te


@router.post("", response_model=IncidentReportResponse, status_code=status.HTTP_201_CREATED)
def create_report(
    payload: IncidentReportCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.scan_id is not None:
        scan = db.query(ScanRecord).filter(
            ScanRecord.id == payload.scan_id, ScanRecord.user_id == current_user.id
        ).first()
        if not scan:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Referenced scan not found.")

    ref_code = f"CS-{datetime.now(timezone.utc).strftime('%Y%m%d')}-{secrets.token_hex(3).upper()}"
    summary_en, summary_te = _build_summaries(payload, ref_code)

    report = IncidentReport(
        user_id=current_user.id,
        scan_id=payload.scan_id,
        reference_code=ref_code,
        category=payload.category,
        description=redact_sensitive_text(payload.description.strip()),
        incident_date=payload.incident_date,
        channel=payload.channel,
        suspected_contact=redact_sensitive_text(payload.suspected_contact) if payload.suspected_contact else None,
        financial_loss_amount=payload.financial_loss_amount,
        currency=payload.currency,
        status=payload.status,
        summary_en=summary_en,
        summary_te=summary_te,
    )
    db.add(report)
    db.commit()
    db.refresh(report)
    return report


@router.get("", response_model=list[IncidentReportResponse])
def list_reports(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return (
        db.query(IncidentReport)
        .filter(IncidentReport.user_id == current_user.id)
        .order_by(desc(IncidentReport.created_at))
        .all()
    )


@router.get("/{report_id}", response_model=IncidentReportResponse)
def get_report(
    report_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    report = db.query(IncidentReport).filter(
        IncidentReport.id == report_id, IncidentReport.user_id == current_user.id
    ).first()
    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Incident report not found.")
    return report


@router.put("/{report_id}", response_model=IncidentReportResponse)
def update_report(
    report_id: int,
    payload: IncidentReportUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    report = db.query(IncidentReport).filter(
        IncidentReport.id == report_id, IncidentReport.user_id == current_user.id
    ).first()
    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Incident report not found.")
    if payload.status is not None:
        report.status = payload.status
    if payload.description is not None:
        report.description = redact_sensitive_text(payload.description.strip())
    if payload.suspected_contact is not None:
        report.suspected_contact = redact_sensitive_text(payload.suspected_contact)
    if payload.financial_loss_amount is not None:
        report.financial_loss_amount = payload.financial_loss_amount
    db.commit()
    db.refresh(report)
    return report


@router.get("/{report_id}/download")
def download_report(
    report_id: int,
    lang: str = "en",
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    report = db.query(IncidentReport).filter(
        IncidentReport.id == report_id, IncidentReport.user_id == current_user.id
    ).first()
    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Incident report not found.")
    content = report.summary_te if lang == "te" else report.summary_en
    return Response(
        content=content.encode("utf-8"),
        media_type="text/plain; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{report.reference_code}.txt"'},
    )


@router.delete("/{report_id}", response_model=MessageResponse)
def delete_report(
    report_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    report = db.query(IncidentReport).filter(
        IncidentReport.id == report_id, IncidentReport.user_id == current_user.id
    ).first()
    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Incident report not found.")
    db.delete(report)
    db.commit()
    return MessageResponse(message="Incident report deleted.")
