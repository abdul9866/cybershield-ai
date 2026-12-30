"""Protected Administrator Dashboard, Analytics, User/Report Management & Audit API."""

from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timedelta, timezone
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import desc, func
from sqlalchemy.orm import Session, joinedload

from app.api.deps import require_admin
from app.db.session import get_db
from app.models.entities import (
    AdminAuditLog,
    DetectionResult,
    IncidentReport,
    ModelVersion,
    ScanRecord,
    User,
)
from app.schemas.api_schemas import (
    AdminReportStatusUpdateRequest,
    AdminUserStatusUpdateRequest,
)
from app.services.risk_engine import get_risk_engine
from app.services.scam_content import CATEGORY_LABELS

router = APIRouter(prefix="/admin", tags=["Administrator"])


def _log_admin_action(
    db: Session,
    admin: User,
    action: str,
    target_type: str | None,
    target_id: str | None,
    details: dict[str, Any] | None,
    request: Request,
) -> None:
    ip = request.client.host if request.client else None
    db.add(AdminAuditLog(
        admin_user_id=admin.id,
        action=action,
        target_type=target_type,
        target_id=target_id,
        details=details or {},
        ip_address=ip,
    ))


@router.get("/dashboard")
def admin_dashboard(
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    total_users = db.query(func.count(User.id)).scalar() or 0
    active_users = db.query(func.count(User.id)).filter(User.is_active.is_(True)).scalar() or 0
    total_scans = db.query(func.count(ScanRecord.id)).scalar() or 0
    high_risk = db.query(func.count(DetectionResult.id)).filter(DetectionResult.risk_level == "HIGH").scalar() or 0
    med_risk = db.query(func.count(DetectionResult.id)).filter(DetectionResult.risk_level == "MEDIUM").scalar() or 0
    low_risk = db.query(func.count(DetectionResult.id)).filter(DetectionResult.risk_level == "LOW").scalar() or 0
    total_reports = db.query(func.count(IncidentReport.id)).scalar() or 0

    recent_rows = (
        db.query(ScanRecord)
        .options(joinedload(ScanRecord.result))
        .order_by(desc(ScanRecord.created_at))
        .limit(12)
        .all()
    )
    recent_detections = [
        {
            "id": s.id,
            "scan_type": s.scan_type,
            "risk_score": s.result.risk_score if s.result else 0,
            "risk_level": s.result.risk_level if s.result else "LOW",
            "scam_category": s.result.scam_category if s.result else "legitimate",
            "scam_category_label": CATEGORY_LABELS.get(s.result.scam_category, {}).get("en", s.result.scam_category) if s.result else "",
            "model_name": s.result.model_name if s.result else "",
            "inference_ms": s.result.inference_ms if s.result else 0.0,
            "created_at": s.created_at.isoformat(),
        }
        for s in recent_rows
    ]

    return {
        "total_users": total_users,
        "active_users": active_users,
        "total_scans": total_scans,
        "high_risk_detections": high_risk,
        "medium_risk_detections": med_risk,
        "low_risk_detections": low_risk,
        "total_reports": total_reports,
        "recent_detections": recent_detections,
    }


@router.get("/analytics")
def admin_analytics(
    days: int = 14,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    days = max(7, min(90, days))
    cutoff = datetime.now(timezone.utc) - timedelta(days=days - 1)

    scans = (
        db.query(ScanRecord.created_at, ScanRecord.scan_type, DetectionResult.risk_level, DetectionResult.scam_category)
        .join(DetectionResult, DetectionResult.scan_id == ScanRecord.id)
        .filter(ScanRecord.created_at >= cutoff)
        .all()
    )

    daily_map: dict[str, dict[str, int]] = {}
    for i in range(days):
        d_str = (cutoff + timedelta(days=i)).strftime("%Y-%m-%d")
        daily_map[d_str] = {"total": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0}

    category_counts: dict[str, int] = defaultdict(int)
    type_counts: dict[str, int] = defaultdict(int)

    for created_at, scan_type, risk_level, scam_category in scans:
        d_str = created_at.strftime("%Y-%m-%d")
        if d_str in daily_map:
            daily_map[d_str]["total"] += 1
            if risk_level in daily_map[d_str]:
                daily_map[d_str][risk_level] += 1
        type_counts[scan_type] += 1
        category_counts[scam_category] += 1

    # Also compute all-time category breakdown for richer analytics
    all_cat_rows = (
        db.query(DetectionResult.scam_category, func.count(DetectionResult.id))
        .group_by(DetectionResult.scam_category)
        .all()
    )
    all_categories = [
        {
            "category": cat,
            "label": CATEGORY_LABELS.get(cat, {}).get("en", cat),
            "count": count,
        }
        for cat, count in sorted(all_cat_rows, key=lambda x: x[1], reverse=True)
    ]

    all_type_rows = (
        db.query(ScanRecord.scan_type, func.count(ScanRecord.id))
        .group_by(ScanRecord.scan_type)
        .all()
    )

    return {
        "daily_activity": [
            {"date": d, **counts} for d, counts in sorted(daily_map.items())
        ],
        "categories": all_categories,
        "scan_types": [{"type": t.upper(), "count": c} for t, c in all_type_rows],
    }


@router.get("/users")
def admin_list_users(
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    users = db.query(User).options(joinedload(User.profile)).order_by(desc(User.created_at)).all()
    scan_counts = dict(
        db.query(ScanRecord.user_id, func.count(ScanRecord.id)).group_by(ScanRecord.user_id).all()
    )
    report_counts = dict(
        db.query(IncidentReport.user_id, func.count(IncidentReport.id)).group_by(IncidentReport.user_id).all()
    )
    # Never expose passwords, hashes, or unnecessary sensitive personal info
    return {
        "users": [
            {
                "id": u.id,
                "email": u.email,
                "full_name": u.profile.full_name if u.profile else u.email.split("@")[0],
                "role": u.role,
                "is_active": u.is_active,
                "scan_count": scan_counts.get(u.id, 0),
                "report_count": report_counts.get(u.id, 0),
                "created_at": u.created_at.isoformat(),
            }
            for u in users
        ]
    }


@router.patch("/users/{user_id}")
def admin_update_user_status(
    user_id: int,
    payload: AdminUserStatusUpdateRequest,
    request: Request,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    if user_id == admin.id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Administrators cannot deactivate their own account.")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
    user.is_active = payload.is_active
    _log_admin_action(
        db, admin, "update_user_status", "user", str(user_id), {"is_active": payload.is_active}, request
    )
    db.commit()
    return {"id": user.id, "is_active": user.is_active, "message": "User status updated."}


@router.get("/reports")
def admin_list_reports(
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    reports = db.query(IncidentReport).order_by(desc(IncidentReport.created_at)).limit(100).all()
    return {
        "reports": [
            {
                "id": r.id,
                "reference_code": r.reference_code,
                "user_id": r.user_id,
                "category": r.category,
                "category_label": CATEGORY_LABELS.get(r.category, {}).get("en", r.category),
                "channel": r.channel,
                "financial_loss_amount": r.financial_loss_amount,
                "currency": r.currency,
                "status": r.status,
                "created_at": r.created_at.isoformat(),
            }
            for r in reports
        ]
    }


@router.patch("/reports/{report_id}")
def admin_update_report_status(
    report_id: int,
    payload: AdminReportStatusUpdateRequest,
    request: Request,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    report = db.query(IncidentReport).filter(IncidentReport.id == report_id).first()
    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found.")
    report.status = payload.status
    _log_admin_action(
        db, admin, "update_report_status", "incident_report", str(report_id), {"status": payload.status}, request
    )
    db.commit()
    return {"id": report.id, "status": report.status}


@router.get("/model-performance")
def admin_model_performance(
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    versions = db.query(ModelVersion).order_by(desc(ModelVersion.trained_at)).all()
    engine = get_risk_engine()
    return {
        "models": [
            {
                "id": m.id,
                "model_type": m.model_type,
                "name": m.name,
                "version": m.version,
                "algorithm": m.algorithm,
                "dataset_source": m.dataset_source,
                "dataset_size": m.dataset_size,
                "accuracy": m.accuracy,
                "precision": m.precision,
                "recall": m.recall,
                "f1_score": m.f1_score,
                "false_positive_rate": m.false_positive_rate,
                "avg_inference_ms": m.avg_inference_ms,
                "confusion_matrix": m.confusion_matrix,
                "is_active": m.is_active,
                "trained_at": m.trained_at.isoformat(),
            }
            for m in versions
        ],
        "evaluation_report": engine.eval_report,
        "models_loaded": engine.models_ready,
    }


@router.get("/audit-logs")
def admin_audit_logs(
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    logs = db.query(AdminAuditLog).order_by(desc(AdminAuditLog.created_at)).limit(50).all()
    return {
        "logs": [
            {
                "id": l.id,
                "admin_user_id": l.admin_user_id,
                "action": l.action,
                "target_type": l.target_type,
                "target_id": l.target_id,
                "details": l.details,
                "created_at": l.created_at.isoformat(),
            }
            for l in logs
        ]
    }
