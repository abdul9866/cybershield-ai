"""Security utilities: bcrypt password hashing, JWT tokens, SSRF guards, upload validation."""

from __future__ import annotations

import hashlib
import ipaddress
import secrets
from datetime import datetime, timedelta, timezone
from typing import Any, Optional
from urllib.parse import urlparse

import bcrypt
import jwt

from app.core.config import get_settings


def hash_password(plain_password: str) -> str:
    salt = bcrypt.gensalt(rounds=12)
    return bcrypt.hashpw(plain_password.encode("utf-8"), salt).decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        return bcrypt.checkpw(
            plain_password.encode("utf-8"),
            hashed_password.encode("utf-8"),
        )
    except (ValueError, TypeError):
        return False


def create_access_token(subject: str, role: str, expires_minutes: Optional[int] = None) -> str:
    settings = get_settings()
    expire_delta = timedelta(minutes=expires_minutes or settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES)
    now = datetime.now(timezone.utc)
    payload: dict[str, Any] = {
        "sub": subject,
        "role": role,
        "iat": int(now.timestamp()),
        "exp": int((now + expire_delta).timestamp()),
        "jti": secrets.token_hex(16),
    }
    return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def decode_access_token(token: str) -> dict[str, Any]:
    settings = get_settings()
    return jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])


def generate_opaque_token() -> tuple[str, str]:
    """Return (raw_token, sha256_hash) so only hashes are persisted in DB."""
    raw = secrets.token_urlsafe(32)
    return raw, hash_opaque_token(raw)


def hash_opaque_token(raw_token: str) -> str:
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


def is_private_or_metadata_url(raw_url: str) -> tuple[bool, str]:
    """Flag private IP ranges, loopback, link-local, and cloud metadata endpoints.

    Note: CyberShield AI NEVER fetches submitted URLs; this provides extra defense-in-depth
    warnings and ensures any future external integration never triggers SSRF.
    """
    url = raw_url.strip()
    if not url.lower().startswith(("http://", "https://")):
        url = "http://" + url
    parsed = urlparse(url)
    scheme = parsed.scheme.lower()
    if scheme not in ("http", "https"):
        return True, f"Disallowed URL scheme: {scheme}"

    host = (parsed.hostname or "").strip("[]").lower()
    if host in {"localhost", "metadata.google.internal", "metadata.aws.internal"}:
        return True, f"Local/internal host detected: {host}"

    try:
        ip = ipaddress.ip_address(host)
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast:
            return True, f"Private/reserved IP address detected: {host}"
    except ValueError:
        pass
    return False, ""


ALLOWED_IMAGE_SIGNATURES = {
    b"\xff\xd8\xff": "jpeg",
    b"\x89PNG\r\n\x1a\n": "png",
}


def validate_image_upload(filename: str, content_type: str, data: bytes, max_bytes: int) -> tuple[bool, str]:
    """Validate uploaded image by size, extension, MIME header, and magic bytes."""
    if not data:
        return False, "Uploaded file is empty."
    if len(data) > max_bytes:
        return False, f"File exceeds maximum allowed size of {max_bytes // (1024 * 1024)} MB."

    lower_name = (filename or "").lower()
    if not lower_name.endswith((".jpg", ".jpeg", ".png")):
        return False, "Only JPG, JPEG, and PNG images are supported."

    allowed_mimes = {"image/jpeg", "image/jpg", "image/png"}
    if content_type and content_type.lower() not in allowed_mimes:
        return False, f"Unsupported MIME type: {content_type}."

    matched = any(data.startswith(sig) for sig in ALLOWED_IMAGE_SIGNATURES)
    if not matched:
        return False, "Invalid image file signature. File content does not match JPG or PNG format."

    return True, "ok"
