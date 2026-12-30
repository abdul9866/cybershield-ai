"""Database bootstrap: create tables, seed initial admin & sync ML model_versions metadata."""

from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import hash_password
from app.db.session import Base, engine
from app.models.entities import ModelVersion, User, UserProfile, UserSetting

logger = logging.getLogger("cybershield.init_db")
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent


def ensure_tables() -> None:
    Base.metadata.create_all(bind=engine)


def seed_initial_admin(db: Session) -> None:
    settings = get_settings()
    if not settings.INITIAL_ADMIN_EMAIL or not settings.INITIAL_ADMIN_PASSWORD:
        return
    existing = db.query(User).filter(User.email == settings.INITIAL_ADMIN_EMAIL.lower()).first()
    if existing:
        return
    admin = User(
        email=settings.INITIAL_ADMIN_EMAIL.lower(),
        hashed_password=hash_password(settings.INITIAL_ADMIN_PASSWORD),
        role="admin",
        is_active=True,
        email_verified=True,
    )
    db.add(admin)
    db.flush()
    db.add(UserProfile(user_id=admin.id, full_name=settings.INITIAL_ADMIN_NAME, preferred_language="en"))
    db.add(UserSetting(user_id=admin.id, language="en", theme="dark"))
    db.commit()
    logger.info("Seeded initial administrator account: %s", admin.email)


def sync_model_versions(db: Session) -> None:
    """Persist real evaluation metrics from trained_models/evaluation_report.json into DB."""
    report_path = PROJECT_ROOT / "trained_models" / "evaluation_report.json"
    if not report_path.exists():
        return
    try:
        report = json.loads(report_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return

    # SMS model
    sms = report.get("sms_fraud")
    if sms:
        exists = db.query(ModelVersion).filter(
            ModelVersion.model_type == "sms_fraud",
            ModelVersion.version == sms.get("version", "1.0.0"),
        ).first()
        metrics = sms["production_model_evaluation"]["pure_uci_test"]
        ds_size = (
            sms["dataset"].get("primary_deduplicated_count", 0)
            + sms["dataset"].get("supplement_count", 0)
        )
        if not exists:
            db.add(ModelVersion(
                model_type="sms_fraud",
                name="CyberShield SMS Fraud Detector",
                version=sms.get("version", "1.0.0"),
                algorithm=sms.get("selected_algorithm", "TF-IDF + LogisticRegression"),
                dataset_source=sms["dataset"].get("primary_source", "UCI SMS Spam Collection"),
                dataset_size=ds_size,
                accuracy=metrics["accuracy"],
                precision=metrics["precision"],
                recall=metrics["recall"],
                f1_score=metrics["f1_score"],
                false_positive_rate=metrics["false_positive_rate"],
                avg_inference_ms=metrics["avg_inference_ms"],
                confusion_matrix=metrics["confusion_matrix"],
                is_active=True,
                artifact_path=sms.get("artifact_path", "trained_models/sms_fraud_model.joblib"),
                trained_at=datetime.now(timezone.utc),
            ))

    # URL model
    url = report.get("phishing_url")
    if url:
        exists = db.query(ModelVersion).filter(
            ModelVersion.model_type == "phishing_url",
            ModelVersion.version == url.get("version", "1.0.0"),
        ).first()
        metrics = url["production_model_evaluation"]
        if not exists:
            db.add(ModelVersion(
                model_type="phishing_url",
                name="CyberShield Phishing URL Detector",
                version=url.get("version", "1.0.0"),
                algorithm=url.get("selected_algorithm", "RandomForest"),
                dataset_source=url["dataset"].get("primary_source", "PhiUSIIL Phishing URL Dataset"),
                dataset_size=url["dataset"].get("sampled_balanced_total", 0),
                accuracy=metrics["accuracy"],
                precision=metrics["precision"],
                recall=metrics["recall"],
                f1_score=metrics["f1_score"],
                false_positive_rate=metrics["false_positive_rate"],
                avg_inference_ms=metrics["avg_inference_ms"],
                confusion_matrix=metrics["confusion_matrix"],
                is_active=True,
                artifact_path=url.get("artifact_path", "trained_models/phishing_url_model.joblib"),
                trained_at=datetime.now(timezone.utc),
            ))

    db.commit()
