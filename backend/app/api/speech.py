"""Future-ready 'Speak Your Problem' (Telugu Voice Input) API architecture stub.

IMPORTANT STATUS:
This module is a PLANNED / ARCHITECTURE-READY endpoint and does NOT invoke any
paid external speech-to-text API unless explicitly configured and approved.
"""

from __future__ import annotations

import os
from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import get_current_user
from app.models.entities import User

router = APIRouter(prefix="/speech", tags=["Speak Your Problem (Future-Ready)"])


def _provider_configured() -> bool:
    return bool(os.getenv("SPEECH_TO_TEXT_PROVIDER") and os.getenv("SPEECH_TO_TEXT_API_KEY"))


@router.get("/status")
def speech_module_status(_current_user: User = Depends(get_current_user)):
    configured = _provider_configured()
    return {
        "module": "speak_your_problem",
        "status": "configured" if configured else "future_ready_not_configured",
        "supported_languages": ["te-IN", "en-IN"],
        "browser_tts_available": True,
        "server_stt_configured": configured,
        "message_en": (
            "Telugu voice-to-incident transcription is architecture-ready. "
            "No paid speech-to-text service is activated without configuration and approval."
        ),
        "message_te": (
            "తెలుగు వాయిస్-టు-టెక్స్ట్ ఫీచర్ భవిష్యత్తు కోసం సిద్ధంగా ఉంది. "
            "అనుమతి మరియు కాన్ఫిగరేషన్ లేకుండా ఎలాంటి చెల్లింపు సేవలు ఆన్ చేయబడవు."
        ),
    }


@router.post("/transcribe-draft")
def transcribe_problem_stub(_current_user: User = Depends(get_current_user)):
    if not _provider_configured():
        raise HTTPException(
            status_code=status.HTTP_501_NOT_IMPLEMENTED,
            detail=(
                "Speak Your Problem (Telugu speech-to-text) is a future-ready module. "
                "Configure SPEECH_TO_TEXT_PROVIDER and SPEECH_TO_TEXT_API_KEY to activate it, "
                "or type/paste your problem in the I've Been Scammed form."
            ),
        )
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Provider adapter awaiting project-owner approval and live integration testing.",
    )
