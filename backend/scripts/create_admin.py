"""Secure interactive CLI script to create or reset a CyberShield AI administrator account.

Usage (from backend/ directory):
    python scripts/create_admin.py

Prompts securely via getpass so passwords are NEVER hardcoded in source code,
committed to Git, or left in shell command history.
"""

from __future__ import annotations

import getpass
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

from app.core.security import hash_password
from app.db.init_db import ensure_tables
from app.db.session import SessionLocal
from app.models.entities import User, UserProfile, UserSetting


def main() -> None:
    ensure_tables()
    email = input("Admin email address: ").strip().lower()
    if not email or "@" not in email or "." not in email.split("@")[-1]:
        print("Error: Please enter a valid email address.")
        sys.exit(1)

    full_name = input("Admin display name [CyberShield Administrator]: ").strip() or "CyberShield Administrator"
    password = getpass.getpass("Admin password (min 12 characters, hidden): ")
    if len(password) < 12:
        print("Error: Administrator password must be at least 12 characters long.")
        sys.exit(1)

    confirm = getpass.getpass("Confirm admin password: ")
    if password != confirm:
        print("Error: Passwords do not match.")
        sys.exit(1)

    db = SessionLocal()
    try:
        user = db.query(User).filter(User.email == email).first()
        if user:
            user.hashed_password = hash_password(password)
            user.role = "admin"
            user.is_active = True
            user.email_verified = True
            if user.profile:
                user.profile.full_name = full_name
            print(f"Updated existing administrator account: {email}")
        else:
            user = User(
                email=email,
                hashed_password=hash_password(password),
                role="admin",
                is_active=True,
                email_verified=True,
            )
            db.add(user)
            db.flush()
            db.add(UserProfile(user_id=user.id, full_name=full_name, preferred_language="en"))
            db.add(UserSetting(user_id=user.id, language="en", theme="light"))
            print(f"Created new administrator account: {email}")
        db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    main()
