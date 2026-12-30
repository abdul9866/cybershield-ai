-- CyberShield AI — Normalized PostgreSQL Schema (Compatible with Supabase PostgreSQL 15+)
-- Mirrors backend/alembic/versions/0001_initial_schema.py and SQLAlchemy ORM models.

CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    hashed_password VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'user',
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    email_verified BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS ix_users_role ON users(role);

CREATE TABLE IF NOT EXISTS user_profiles (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
    full_name VARCHAR(120) NOT NULL,
    phone VARCHAR(30),
    preferred_language VARCHAR(5) NOT NULL DEFAULT 'en',
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS user_settings (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
    language VARCHAR(5) NOT NULL DEFAULT 'en',
    sms_scanning_enabled BOOLEAN NOT NULL DEFAULT TRUE,
    high_risk_alerts BOOLEAN NOT NULL DEFAULT TRUE,
    weekly_summary BOOLEAN NOT NULL DEFAULT FALSE,
    family_alert_enabled BOOLEAN NOT NULL DEFAULT FALSE,
    data_retention_enabled BOOLEAN NOT NULL DEFAULT TRUE,
    theme VARCHAR(10) NOT NULL DEFAULT 'dark',
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS auth_tokens (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    token_hash VARCHAR(128) NOT NULL UNIQUE,
    token_type VARCHAR(30) NOT NULL,
    expires_at TIMESTAMPTZ NOT NULL,
    used_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS ix_auth_tokens_user_id ON auth_tokens(user_id);

CREATE TABLE IF NOT EXISTS model_versions (
    id SERIAL PRIMARY KEY,
    model_type VARCHAR(40) NOT NULL,
    name VARCHAR(120) NOT NULL,
    version VARCHAR(30) NOT NULL,
    algorithm VARCHAR(120) NOT NULL,
    dataset_source TEXT NOT NULL,
    dataset_size INTEGER NOT NULL DEFAULT 0,
    accuracy DOUBLE PRECISION NOT NULL DEFAULT 0,
    precision DOUBLE PRECISION NOT NULL DEFAULT 0,
    recall DOUBLE PRECISION NOT NULL DEFAULT 0,
    f1_score DOUBLE PRECISION NOT NULL DEFAULT 0,
    false_positive_rate DOUBLE PRECISION NOT NULL DEFAULT 0,
    avg_inference_ms DOUBLE PRECISION NOT NULL DEFAULT 0,
    confusion_matrix JSONB,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    artifact_path VARCHAR(255) NOT NULL,
    trained_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS ix_model_versions_model_type ON model_versions(model_type);

CREATE TABLE IF NOT EXISTS scan_records (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    scan_type VARCHAR(20) NOT NULL,
    input_summary VARCHAR(300) NOT NULL,
    extracted_text TEXT,
    source_meta JSONB,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS ix_scan_records_user_created ON scan_records(user_id, created_at);
CREATE INDEX IF NOT EXISTS ix_scan_records_type ON scan_records(scan_type);

CREATE TABLE IF NOT EXISTS detection_results (
    id SERIAL PRIMARY KEY,
    scan_id INTEGER NOT NULL UNIQUE REFERENCES scan_records(id) ON DELETE CASCADE,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    model_version_id INTEGER REFERENCES model_versions(id) ON DELETE SET NULL,
    risk_score INTEGER NOT NULL CHECK (risk_score >= 0 AND risk_score <= 100),
    risk_level VARCHAR(10) NOT NULL,
    prediction_label VARCHAR(30) NOT NULL,
    scam_category VARCHAR(60) NOT NULL,
    model_confidence DOUBLE PRECISION NOT NULL,
    model_name VARCHAR(120) NOT NULL,
    is_uncertain BOOLEAN NOT NULL DEFAULT FALSE,
    indicators JSONB NOT NULL DEFAULT '[]'::jsonb,
    explanation_en TEXT NOT NULL,
    explanation_te TEXT NOT NULL,
    recommendation_en TEXT NOT NULL,
    recommendation_te TEXT NOT NULL,
    inference_ms DOUBLE PRECISION NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS ix_detection_results_user_id ON detection_results(user_id);
CREATE INDEX IF NOT EXISTS ix_detection_results_risk_level ON detection_results(risk_level);
CREATE INDEX IF NOT EXISTS ix_detection_results_category ON detection_results(scam_category);

CREATE TABLE IF NOT EXISTS incident_reports (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    scan_id INTEGER REFERENCES scan_records(id) ON DELETE SET NULL,
    reference_code VARCHAR(40) NOT NULL UNIQUE,
    category VARCHAR(60) NOT NULL,
    description TEXT NOT NULL,
    incident_date VARCHAR(40),
    channel VARCHAR(40) NOT NULL,
    suspected_contact VARCHAR(255),
    financial_loss_amount DOUBLE PRECISION,
    currency VARCHAR(10) NOT NULL DEFAULT 'INR',
    status VARCHAR(25) NOT NULL DEFAULT 'draft',
    summary_en TEXT NOT NULL,
    summary_te TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS ix_incident_reports_user_id ON incident_reports(user_id);

CREATE TABLE IF NOT EXISTS trusted_contacts (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name VARCHAR(120) NOT NULL,
    relationship_label VARCHAR(60) NOT NULL DEFAULT 'Family',
    email VARCHAR(255),
    phone VARCHAR(30),
    consent_given BOOLEAN NOT NULL DEFAULT FALSE,
    consent_at TIMESTAMPTZ,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS ix_trusted_contacts_user_id ON trusted_contacts(user_id);

CREATE TABLE IF NOT EXISTS notifications (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    contact_id INTEGER REFERENCES trusted_contacts(id) ON DELETE SET NULL,
    notification_type VARCHAR(35) NOT NULL,
    title VARCHAR(180) NOT NULL,
    message TEXT NOT NULL,
    channel VARCHAR(20) NOT NULL DEFAULT 'in_app',
    delivery_status VARCHAR(30) NOT NULL DEFAULT 'delivered',
    is_read BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS ix_notifications_user_id ON notifications(user_id);

CREATE TABLE IF NOT EXISTS admin_audit_logs (
    id SERIAL PRIMARY KEY,
    admin_user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    action VARCHAR(80) NOT NULL,
    target_type VARCHAR(50),
    target_id VARCHAR(50),
    details JSONB,
    ip_address VARCHAR(64),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS ix_admin_audit_logs_admin_user_id ON admin_audit_logs(admin_user_id);
