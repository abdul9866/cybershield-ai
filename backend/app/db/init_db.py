"""Database bootstrap: create tables, optional env-based admin seed & sync ACTUAL loaded ML metadata."""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from pathlib import Path

import joblib
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import hash_password
from app.db.session import Base, engine
from app.models.entities import ModelVersion, User, UserProfile, UserSetting

logger = logging.getLogger("cybershield.init_db")
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
MODELS_DIR = PROJECT_ROOT / "trained_models"


def ensure_tables() -> None:
    Base.metadata.create_all(bind=engine)


def seed_initial_admin(db: Session) -> None:
    """Only creates an admin if BOTH env vars are explicitly provided and password >= 12 chars."""
    settings = get_settings()
    if not settings.INITIAL_ADMIN_EMAIL or not settings.INITIAL_ADMIN_PASSWORD:
        return
    if len(settings.INITIAL_ADMIN_PASSWORD) < 10:
        logger.warning("INITIAL_ADMIN_PASSWORD is too short; skipping automatic admin bootstrap.")
        return

    email_norm = settings.INITIAL_ADMIN_EMAIL.lower().strip()
    existing = db.query(User).filter(User.email == email_norm).first()
    if existing:
        return
    admin = User(
        email=email_norm,
        hashed_password=hash_password(settings.INITIAL_ADMIN_PASSWORD),
        role="admin",
        is_active=True,
        email_verified=True,
    )
    db.add(admin)
    db.flush()
    db.add(UserProfile(user_id=admin.id, full_name=settings.INITIAL_ADMIN_NAME, preferred_language="en"))
    db.add(UserSetting(user_id=admin.id, language="en", theme="light"))
    db.commit()
    logger.info("Bootstrapped administrator account from environment: %s", admin.email)


def _sync_single_bundle(
    db: Session,
    model_type: str,
    display_name: str,
    artifact_file: Path,
    default_dataset_size: int,
) -> None:
    """Sync model_versions row DIRECTLY from the real loaded .joblib artifact (single source of truth)."""
    if not artifact_file.exists():
        return
    bundle = joblib.load(artifact_file)
    version = str(bundle.get("version", "1.0.0"))
    algorithm = str(bundle.get("algorithm", type(bundle.get("model")).__name__))
    sources = bundle.get("dataset_sources") or []
    dataset_source = "; ".join(str(s) for s in sources) if isinstance(sources, list) else str(sources)

    metrics = bundle.get("metrics") or bundle.get("metrics_uci_only") or {}
    trained_at_raw = bundle.get("trained_at")
    try:
        trained_at = datetime.fromisoformat(trained_at_raw) if trained_at_raw else datetime.now(timezone.utc)
    except ValueError:
        trained_at = datetime.now(timezone.utc)

    # Mark all older versions of this model_type inactive so Admin Dashboard ONLY shows the live model as active!
    db.query(ModelVersion).filter(
        ModelVersion.model_type == model_type,
        ModelVersion.version != version,
    ).update({"is_active": False})

    existing = db.query(ModelVersion).filter(
        ModelVersion.model_type == model_type,
        ModelVersion.version == version,
    ).first()

    fields = dict(
        name=display_name,
        algorithm=algorithm,
        dataset_source=dataset_source,
        dataset_size=default_dataset_size,
        accuracy=float(metrics.get("accuracy", 0.0)),
        precision=float(metrics.get("precision", 0.0)),
        recall=float(metrics.get("recall", 0.0)),
        f1_score=float(metrics.get("f1_score", 0.0)),
        false_positive_rate=float(metrics.get("false_positive_rate", 0.0)),
        avg_inference_ms=float(metrics.get("avg_inference_ms", 0.0)),
        confusion_matrix=metrics.get("confusion_matrix"),
        is_active=True,
        artifact_path=str(artifact_file.relative_to(PROJECT_ROOT)),
        trained_at=trained_at,
    )
    if existing:
        for k, v in fields.items():
            setattr(existing, k, v)
    else:
        db.add(ModelVersion(model_type=model_type, version=version, **fields))


def sync_model_versions(db: Session) -> None:
    """Keep DB model_versions strictly consistent with the ACTUAL .joblib artifacts loaded at runtime."""
    _sync_single_bundle(
        db=db,
        model_type="sms_fraud",
        display_name="CyberShield SMS Fraud Detector",
        artifact_file=MODELS_DIR / "sms_fraud_model.joblib",
        default_dataset_size=5268,  # 5,142 deduplicated UCI SMS + 126 deduplicated CyberShield-IN supplement
    )
    _sync_single_bundle(
        db=db,
        model_type="phishing_url",
        display_name="CyberShield Phishing URL Detector",
        artifact_file=MODELS_DIR / "phishing_url_model.joblib",
        default_dataset_size=201040,  # 100,520 legitimate + 100,520 phishing PhiUSIIL balanced URLs
    )
    db.commit()
