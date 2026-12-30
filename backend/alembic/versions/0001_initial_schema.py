"""Initial normalized schema for CyberShield AI.

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-12-30 14:55:00
"""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision = "0001_initial_schema"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("hashed_password", sa.String(length=255), nullable=False),
        sa.Column("role", sa.String(length=20), nullable=False, server_default="user"),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("email_verified", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_users_id", "users", ["id"])
    op.create_index("ix_users_email", "users", ["email"], unique=True)
    op.create_index("ix_users_role", "users", ["role"])

    op.create_table(
        "user_profiles",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("full_name", sa.String(length=120), nullable=False),
        sa.Column("phone", sa.String(length=30), nullable=True),
        sa.Column("preferred_language", sa.String(length=5), nullable=False, server_default="en"),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_user_profiles_user_id", "user_profiles", ["user_id"], unique=True)

    op.create_table(
        "user_settings",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("language", sa.String(length=5), nullable=False, server_default="en"),
        sa.Column("sms_scanning_enabled", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("high_risk_alerts", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("weekly_summary", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("family_alert_enabled", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("data_retention_enabled", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("theme", sa.String(length=10), nullable=False, server_default="dark"),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_user_settings_user_id", "user_settings", ["user_id"], unique=True)

    op.create_table(
        "auth_tokens",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("token_hash", sa.String(length=128), nullable=False),
        sa.Column("token_type", sa.String(length=30), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("used_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_auth_tokens_user_id", "auth_tokens", ["user_id"])
    op.create_index("ix_auth_tokens_token_hash", "auth_tokens", ["token_hash"], unique=True)

    op.create_table(
        "model_versions",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("model_type", sa.String(length=40), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("version", sa.String(length=30), nullable=False),
        sa.Column("algorithm", sa.String(length=120), nullable=False),
        sa.Column("dataset_source", sa.Text(), nullable=False),
        sa.Column("dataset_size", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("accuracy", sa.Float(), nullable=False, server_default="0"),
        sa.Column("precision", sa.Float(), nullable=False, server_default="0"),
        sa.Column("recall", sa.Float(), nullable=False, server_default="0"),
        sa.Column("f1_score", sa.Float(), nullable=False, server_default="0"),
        sa.Column("false_positive_rate", sa.Float(), nullable=False, server_default="0"),
        sa.Column("avg_inference_ms", sa.Float(), nullable=False, server_default="0"),
        sa.Column("confusion_matrix", sa.JSON(), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("artifact_path", sa.String(length=255), nullable=False),
        sa.Column("trained_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_model_versions_model_type", "model_versions", ["model_type"])

    op.create_table(
        "scan_records",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("scan_type", sa.String(length=20), nullable=False),
        sa.Column("input_summary", sa.String(length=300), nullable=False),
        sa.Column("extracted_text", sa.Text(), nullable=True),
        sa.Column("source_meta", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_scan_records_id", "scan_records", ["id"])
    op.create_index("ix_scan_records_user_id", "scan_records", ["user_id"])
    op.create_index("ix_scan_records_user_created", "scan_records", ["user_id", "created_at"])
    op.create_index("ix_scan_records_type", "scan_records", ["scan_type"])

    op.create_table(
        "detection_results",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("scan_id", sa.Integer(), sa.ForeignKey("scan_records.id", ondelete="CASCADE"), nullable=False, unique=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("model_version_id", sa.Integer(), sa.ForeignKey("model_versions.id", ondelete="SET NULL"), nullable=True),
        sa.Column("risk_score", sa.Integer(), nullable=False),
        sa.Column("risk_level", sa.String(length=10), nullable=False),
        sa.Column("prediction_label", sa.String(length=30), nullable=False),
        sa.Column("scam_category", sa.String(length=60), nullable=False),
        sa.Column("model_confidence", sa.Float(), nullable=False),
        sa.Column("model_name", sa.String(length=120), nullable=False),
        sa.Column("is_uncertain", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("indicators", sa.JSON(), nullable=False),
        sa.Column("explanation_en", sa.Text(), nullable=False),
        sa.Column("explanation_te", sa.Text(), nullable=False),
        sa.Column("recommendation_en", sa.Text(), nullable=False),
        sa.Column("recommendation_te", sa.Text(), nullable=False),
        sa.Column("inference_ms", sa.Float(), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_detection_results_id", "detection_results", ["id"])
    op.create_index("ix_detection_results_user_id", "detection_results", ["user_id"])
    op.create_index("ix_detection_results_risk_level", "detection_results", ["risk_level"])
    op.create_index("ix_detection_results_category", "detection_results", ["scam_category"])

    op.create_table(
        "incident_reports",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("scan_id", sa.Integer(), sa.ForeignKey("scan_records.id", ondelete="SET NULL"), nullable=True),
        sa.Column("reference_code", sa.String(length=40), nullable=False),
        sa.Column("category", sa.String(length=60), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("incident_date", sa.String(length=40), nullable=True),
        sa.Column("channel", sa.String(length=40), nullable=False),
        sa.Column("suspected_contact", sa.String(length=255), nullable=True),
        sa.Column("financial_loss_amount", sa.Float(), nullable=True),
        sa.Column("currency", sa.String(length=10), nullable=False, server_default="INR"),
        sa.Column("status", sa.String(length=25), nullable=False, server_default="draft"),
        sa.Column("summary_en", sa.Text(), nullable=False),
        sa.Column("summary_te", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_incident_reports_id", "incident_reports", ["id"])
    op.create_index("ix_incident_reports_user_id", "incident_reports", ["user_id"])
    op.create_index("ix_incident_reports_reference_code", "incident_reports", ["reference_code"], unique=True)

    op.create_table(
        "trusted_contacts",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("relationship_label", sa.String(length=60), nullable=False, server_default="Family"),
        sa.Column("email", sa.String(length=255), nullable=True),
        sa.Column("phone", sa.String(length=30), nullable=True),
        sa.Column("consent_given", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("consent_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_trusted_contacts_id", "trusted_contacts", ["id"])
    op.create_index("ix_trusted_contacts_user_id", "trusted_contacts", ["user_id"])

    op.create_table(
        "notifications",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("contact_id", sa.Integer(), sa.ForeignKey("trusted_contacts.id", ondelete="SET NULL"), nullable=True),
        sa.Column("notification_type", sa.String(length=35), nullable=False),
        sa.Column("title", sa.String(length=180), nullable=False),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("channel", sa.String(length=20), nullable=False, server_default="in_app"),
        sa.Column("delivery_status", sa.String(length=30), nullable=False, server_default="delivered"),
        sa.Column("is_read", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_notifications_id", "notifications", ["id"])
    op.create_index("ix_notifications_user_id", "notifications", ["user_id"])

    op.create_table(
        "admin_audit_logs",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("admin_user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("action", sa.String(length=80), nullable=False),
        sa.Column("target_type", sa.String(length=50), nullable=True),
        sa.Column("target_id", sa.String(length=50), nullable=True),
        sa.Column("details", sa.JSON(), nullable=True),
        sa.Column("ip_address", sa.String(length=64), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_admin_audit_logs_id", "admin_audit_logs", ["id"])
    op.create_index("ix_admin_audit_logs_admin_user_id", "admin_audit_logs", ["admin_user_id"])


def downgrade() -> None:
    op.drop_table("admin_audit_logs")
    op.drop_table("notifications")
    op.drop_table("trusted_contacts")
    op.drop_table("incident_reports")
    op.drop_table("detection_results")
    op.drop_table("scan_records")
    op.drop_table("model_versions")
    op.drop_table("auth_tokens")
    op.drop_table("user_settings")
    op.drop_table("user_profiles")
    op.drop_table("users")
