"""Optional external Threat Intelligence lookup for Phishing URL Detection.

Safely queries verified APIs (Google Safe Browsing v4 / VirusTotal v3) ONLY when
credentials are configured in environment variables. Never connects to the
submitted URL itself (100% SSRF-safe).
"""

from __future__ import annotations

import base64
import logging
from typing import Any

import httpx

from app.core.config import get_settings

logger = logging.getLogger("cybershield.threat_intel")


def check_url_threat_intel(url: str) -> dict[str, Any]:
    """Query configured threat intelligence providers for a URL.

    Returns a structured dict summarizing provider results or indicating none configured.
    """
    settings = get_settings()
    result: dict[str, Any] = {
        "providers_configured": [],
        "malicious_flagged": False,
        "findings": [],
    }

    if settings.GOOGLE_SAFE_BROWSING_API_KEY:
        result["providers_configured"].append("google_safe_browsing")
        try:
            endpoint = f"https://safebrowsing.googleapis.com/v4/threatMatches:find?key={settings.GOOGLE_SAFE_BROWSING_API_KEY}"
            body = {
                "client": {"clientId": "cybershield-ai", "clientVersion": settings.APP_VERSION},
                "threatInfo": {
                    "threatTypes": ["MALWARE", "SOCIAL_ENGINEERING", "UNWANTED_SOFTWARE", "POTENTIALLY_HARMFUL_APPLICATION"],
                    "platformTypes": ["ANY_PLATFORM"],
                    "threatEntryTypes": ["URL"],
                    "threatEntries": [{"url": url}],
                },
            }
            resp = httpx.post(endpoint, json=body, timeout=5.0)
            if resp.status_code == 200:
                matches = resp.json().get("matches", [])
                if matches:
                    result["malicious_flagged"] = True
                    threat_types = sorted({m.get("threatType", "UNKNOWN") for m in matches})
                    result["findings"].append({
                        "provider": "Google Safe Browsing",
                        "status": "flagged",
                        "detail": f"Matched threat types: {', '.join(threat_types)}",
                    })
                else:
                    result["findings"].append({
                        "provider": "Google Safe Browsing",
                        "status": "clean",
                        "detail": "No match in Safe Browsing database.",
                    })
        except Exception as exc:
            logger.warning("Google Safe Browsing lookup failed: %s", exc)

    if settings.VIRUSTOTAL_API_KEY:
        result["providers_configured"].append("virustotal")
        try:
            url_id = base64.urlsafe_b64encode(url.encode("utf-8")).decode("utf-8").rstrip("=")
            resp = httpx.get(
                f"https://www.virustotal.com/api/v3/urls/{url_id}",
                headers={"x-apikey": settings.VIRUSTOTAL_API_KEY},
                timeout=5.0,
            )
            if resp.status_code == 200:
                stats = resp.json().get("data", {}).get("attributes", {}).get("last_analysis_stats", {})
                malicious = int(stats.get("malicious", 0))
                suspicious = int(stats.get("suspicious", 0))
                if malicious > 0 or suspicious > 0:
                    result["malicious_flagged"] = True
                    result["findings"].append({
                        "provider": "VirusTotal",
                        "status": "flagged",
                        "detail": f"Flagged malicious by {malicious} and suspicious by {suspicious} security vendors.",
                    })
                else:
                    result["findings"].append({
                        "provider": "VirusTotal",
                        "status": "clean",
                        "detail": "No vendor flagged this URL in cached report.",
                    })
        except Exception as exc:
            logger.warning("VirusTotal lookup failed: %s", exc)

    return result
