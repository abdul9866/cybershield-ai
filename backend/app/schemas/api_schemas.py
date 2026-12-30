"""Pydantic request and response schemas for CyberShield AI REST API."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal, Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field


# ---------- Common ----------
class MessageResponse(BaseModel):
    message: str


# ---------- Auth ----------
class RegisterRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    phone: Optional[str] = Field(default=None, max_length=30)
    preferred_language: Literal["en", "te"] = "en"


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str = Field(min_length=10, max_length=256)
    new_password: str = Field(min_length=8, max_length=128)


class VerifyEmailRequest(BaseModel):
    token: str = Field(min_length=10, max_length=256)


class ProfileUpdateRequest(BaseModel):
    full_name: Optional[str] = Field(default=None, min_length=2, max_length=120)
    phone: Optional[str] = Field(default=None, max_length=30)
    preferred_language: Optional[Literal["en", "te"]] = None


class UserResponse(BaseModel):
    id: int
    email: str
    role: str
    is_active: bool
    email_verified: bool
    full_name: str
    phone: Optional[str] = None
    preferred_language: str = "en"
    created_at: datetime


class AuthTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in_minutes: int
    user: UserResponse


# ---------- Scanning & Risk Assessment ----------
class SMSScanRequest(BaseModel):
    message: str = Field(min_length=3, max_length=4000)
    language: Optional[Literal["en", "te"]] = None


class URLScanRequest(BaseModel):
    url: str = Field(min_length=3, max_length=2048)
    language: Optional[Literal["en", "te"]] = None


class IndicatorItem(BaseModel):
    type: str
    name: str
    weight: float
    severity: str
    description_en: str
    description_te: str


class ScanResultResponse(BaseModel):
    scan_id: Optional[int] = None
    scan_type: str
    input_summary: str
    extracted_text: Optional[str] = None
    risk_score: int = Field(ge=0, le=100)
    risk_level: Literal["LOW", "MEDIUM", "HIGH"]
    prediction_label: Literal["fraud", "suspicious", "legitimate", "uncertain"]
    scam_category: str
    scam_category_label_en: str
    scam_category_label_te: str
    model_confidence: float = Field(ge=0.0, le=1.0)
    model_name: str
    is_uncertain: bool
    language: str
    explanation: str
    explanation_en: str
    explanation_te: str
    recommendation: str
    recommendation_en: str
    recommendation_te: str
    indicators: list[dict[str, Any]]
    suspicious_keywords: list[str] = []
    extracted_details: dict[str, Any] = {}
    disclaimer: str
    inference_ms: float
    saved_to_history: bool
    created_at: datetime


# ---------- History ----------
class HistoryListResponse(BaseModel):
    items: list[dict[str, Any]]
    total: int
    page: int
    page_size: int
    total_pages: int


# ---------- Dashboard ----------
class DashboardResponse(BaseModel):
    greeting_name: str
    protection_status: str
    total_scans: int
    high_risk_alerts: int
    medium_risk_alerts: int
    low_risk_scans: int
    reports_drafted: int
    unread_notifications: int
    recent_scans: list[dict[str, Any]]
    safety_tips: list[dict[str, str]]
    scam_categories_summary: list[dict[str, Any]]


# ---------- Incident Reports ----------
class IncidentReportCreateRequest(BaseModel):
    scan_id: Optional[int] = None
    category: str = Field(min_length=2, max_length=60)
    description: str = Field(min_length=10, max_length=4000)
    incident_date: Optional[str] = Field(default=None, max_length=40)
    channel: str = Field(min_length=2, max_length=40)
    suspected_contact: Optional[str] = Field(default=None, max_length=255)
    financial_loss_amount: Optional[float] = Field(default=None, ge=0.0)
    currency: str = Field(default="INR", max_length=10)
    status: Literal["draft", "saved", "ready_to_file"] = "saved"


class IncidentReportUpdateRequest(BaseModel):
    status: Optional[Literal["draft", "saved", "ready_to_file"]] = None
    description: Optional[str] = Field(default=None, min_length=10, max_length=4000)
    suspected_contact: Optional[str] = Field(default=None, max_length=255)
    financial_loss_amount: Optional[float] = Field(default=None, ge=0.0)


class IncidentReportResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    reference_code: str
    scan_id: Optional[int]
    category: str
    description: str
    incident_date: Optional[str]
    channel: str
    suspected_contact: Optional[str]
    financial_loss_amount: Optional[float]
    currency: str
    status: str
    summary_en: str
    summary_te: str
    created_at: datetime
    updated_at: datetime


# ---------- Settings ----------
class SettingsResponse(BaseModel):
    language: Literal["en", "te"]
    sms_scanning_enabled: bool
    high_risk_alerts: bool
    weekly_summary: bool
    family_alert_enabled: bool
    data_retention_enabled: bool
    theme: Literal["dark", "light"]
    sms_disclaimer: str
    external_notifications: dict[str, bool]


class SettingsUpdateRequest(BaseModel):
    language: Optional[Literal["en", "te"]] = None
    sms_scanning_enabled: Optional[bool] = None
    high_risk_alerts: Optional[bool] = None
    weekly_summary: Optional[bool] = None
    family_alert_enabled: Optional[bool] = None
    data_retention_enabled: Optional[bool] = None
    theme: Optional[Literal["dark", "light"]] = None


# ---------- Trusted Contacts / Family Alert ----------
class TrustedContactCreateRequest(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    relationship_label: str = Field(default="Family", max_length=60)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(default=None, max_length=30)
    consent_given: bool


class TrustedContactResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    relationship_label: str
    email: Optional[str]
    phone: Optional[str]
    consent_given: bool
    consent_at: Optional[datetime]
    is_active: bool
    created_at: datetime


class FamilyAlertTriggerRequest(BaseModel):
    contact_id: int
    scan_id: Optional[int] = None
    note: Optional[str] = Field(default=None, max_length=300)


# ---------- Admin ----------
class AdminUserStatusUpdateRequest(BaseModel):
    is_active: bool


class AdminReportStatusUpdateRequest(BaseModel):
    status: Literal["draft", "saved", "ready_to_file"]
