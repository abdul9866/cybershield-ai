"""Authentication, profile, password reset, email verification, and account deletion API."""

from __future__ import annotations

import logging
import smtplib
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.config import get_settings
from app.core.security import (
    create_access_token,
    generate_opaque_token,
    hash_opaque_token,
    hash_password,
    verify_password,
)
from app.db.session import get_db
from app.models.entities import AuthToken, Notification, User, UserProfile, UserSetting
from app.schemas.api_schemas import (
    AuthTokenResponse,
    ForgotPasswordRequest,
    LoginRequest,
    MessageResponse,
    ProfileUpdateRequest,
    RegisterRequest,
    ResetPasswordRequest,
    UserResponse,
    VerifyEmailRequest,
)

logger = logging.getLogger("cybershield.auth")
router = APIRouter(prefix="/auth", tags=["Authentication"])


def _serialize_user(user: User) -> UserResponse:
    profile = user.profile
    return UserResponse(
        id=user.id,
        email=user.email,
        role=user.role,
        is_active=user.is_active,
        email_verified=user.email_verified,
        full_name=profile.full_name if profile else user.email.split("@")[0],
        phone=profile.phone if profile else None,
        preferred_language=profile.preferred_language if profile else "en",
        created_at=user.created_at,
    )


def _send_email_optional(to_email: str, subject: str, body: str) -> bool:
    settings = get_settings()
    if not settings.smtp_configured:
        return False
    try:
        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = settings.SMTP_FROM_EMAIL
        msg["To"] = to_email
        msg.set_content(body)
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=10) as server:
            server.starttls()
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            server.send_message(msg)
        return True
    except Exception as exc:
        logger.warning("SMTP send failed: %s", exc)
        return False


@router.post("/register", response_model=AuthTokenResponse, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    settings = get_settings()
    email_norm = payload.email.lower().strip()
    if db.query(User).filter(User.email == email_norm).first():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="An account with this email already exists.")

    user = User(
        email=email_norm,
        hashed_password=hash_password(payload.password),
        role="user",  # Never allow self-registration as admin
        is_active=True,
        email_verified=False,
    )
    db.add(user)
    db.flush()

    db.add(UserProfile(
        user_id=user.id,
        full_name=payload.full_name.strip(),
        phone=payload.phone.strip() if payload.phone else None,
        preferred_language=payload.preferred_language,
    ))
    db.add(UserSetting(
        user_id=user.id,
        language=payload.preferred_language,
        theme="dark",
    ))

    raw_verify, hash_verify = generate_opaque_token()
    db.add(AuthToken(
        user_id=user.id,
        token_hash=hash_verify,
        token_type="email_verify",
        expires_at=datetime.now(timezone.utc) + timedelta(hours=24),
    ))
    db.add(Notification(
        user_id=user.id,
        notification_type="system",
        title="Welcome to CyberShield AI",
        message="Your account is protected. Remember: AI predictions are probabilistic and cannot guarantee detection of every fraud.",
        channel="in_app",
        delivery_status="delivered",
    ))
    db.commit()
    db.refresh(user)

    verify_link = f"{settings.FRONTEND_BASE_URL}/verify-email?token={raw_verify}"
    _send_email_optional(
        email_norm,
        "Verify your CyberShield AI email",
        f"Welcome to CyberShield AI! Verify your email using this link: {verify_link}",
    )

    token = create_access_token(str(user.id), user.role)
    return AuthTokenResponse(
        access_token=token,
        expires_in_minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES,
        user=_serialize_user(user),
    )


@router.post("/login", response_model=AuthTokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    settings = get_settings()
    email_norm = payload.email.lower().strip()
    user = db.query(User).filter(User.email == email_norm).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password.")
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account has been deactivated by an administrator.")

    token = create_access_token(str(user.id), user.role)
    return AuthTokenResponse(
        access_token=token,
        expires_in_minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES,
        user=_serialize_user(user),
    )


@router.post("/logout", response_model=MessageResponse)
def logout(_current_user: User = Depends(get_current_user)):
    # Stateless JWT logout; client discards bearer token securely.
    return MessageResponse(message="Logged out successfully.")


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return _serialize_user(current_user)


@router.put("/profile", response_model=UserResponse)
def update_profile(
    payload: ProfileUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = current_user.profile
    if profile is None:
        profile = UserProfile(user_id=current_user.id, full_name=current_user.email.split("@")[0])
        db.add(profile)
    if payload.full_name is not None:
        profile.full_name = payload.full_name.strip()
    if payload.phone is not None:
        profile.phone = payload.phone.strip() or None
    if payload.preferred_language is not None:
        profile.preferred_language = payload.preferred_language
        if current_user.settings:
            current_user.settings.language = payload.preferred_language
    db.commit()
    db.refresh(current_user)
    return _serialize_user(current_user)


@router.post("/forgot-password", response_model=MessageResponse)
def forgot_password(payload: ForgotPasswordRequest, db: Session = Depends(get_db)):
    settings = get_settings()
    email_norm = payload.email.lower().strip()
    user = db.query(User).filter(User.email == email_norm).first()
    if user and user.is_active:
        raw_tok, tok_hash = generate_opaque_token()
        db.add(AuthToken(
            user_id=user.id,
            token_hash=tok_hash,
            token_type="password_reset",
            expires_at=datetime.now(timezone.utc) + timedelta(minutes=30),
        ))
        db.commit()
        reset_link = f"{settings.FRONTEND_BASE_URL}/reset-password?token={raw_tok}"
        sent = _send_email_optional(
            email_norm,
            "CyberShield AI Password Reset",
            f"Reset your password using this link (valid 30 minutes): {reset_link}",
        )
        if not sent:
            logger.info("SMTP not configured; password reset requested for %s (token issued securely in DB).", email_norm)
    # Generic response prevents email enumeration
    return MessageResponse(
        message="If an account with that email exists, password reset instructions have been processed. (Configure SMTP in production to deliver emails.)"
    )


@router.post("/reset-password", response_model=MessageResponse)
def reset_password(payload: ResetPasswordRequest, db: Session = Depends(get_db)):
    tok_hash = hash_opaque_token(payload.token.strip())
    record = db.query(AuthToken).filter(
        AuthToken.token_hash == tok_hash,
        AuthToken.token_type == "password_reset",
        AuthToken.used_at.is_(None),
    ).first()
    if not record or record.expires_at.replace(tzinfo=timezone.utc) < datetime.now(timezone.utc):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or expired password reset token.")

    user = db.query(User).filter(User.id == record.user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")

    user.hashed_password = hash_password(payload.new_password)
    record.used_at = datetime.now(timezone.utc)
    db.commit()
    return MessageResponse(message="Password has been reset successfully.")


@router.post("/verify-email", response_model=MessageResponse)
def verify_email(payload: VerifyEmailRequest, db: Session = Depends(get_db)):
    tok_hash = hash_opaque_token(payload.token.strip())
    record = db.query(AuthToken).filter(
        AuthToken.token_hash == tok_hash,
        AuthToken.token_type == "email_verify",
        AuthToken.used_at.is_(None),
    ).first()
    if not record or record.expires_at.replace(tzinfo=timezone.utc) < datetime.now(timezone.utc):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or expired email verification token.")

    user = db.query(User).filter(User.id == record.user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")

    user.email_verified = True
    record.used_at = datetime.now(timezone.utc)
    db.commit()
    return MessageResponse(message="Email address verified successfully.")


@router.delete("/account", response_model=MessageResponse)
def delete_account(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    db.delete(current_user)
    db.commit()
    return MessageResponse(message="Your account and associated data have been permanently deleted.")
