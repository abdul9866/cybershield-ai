"""Shared, leak-free feature extraction for CyberShield AI SMS & URL models.

Both offline training (ml/train_models.py) and online FastAPI inference import
this module so feature calculation is guaranteed identical (zero train/serve skew).
"""

from __future__ import annotations

import ipaddress
import math
import re
from collections import Counter
from typing import Any
from urllib.parse import unquote, urlparse

# Suspicious TLDs commonly abused in phishing campaigns
SUSPICIOUS_TLDS = {
    "xyz", "top", "click", "link", "info", "online", "site", "website",
    "club", "live", "vip", "win", "bid", "buzz", "tk", "ml", "ga", "cf",
    "gq", "pw", "cc", "su", "rest", "icu", "monster", "shop", "support",
    "security", "work", "loan", "date", "stream", "download", "zip", "mov",
}

URL_SHORTENERS = {
    "bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly", "is.gd", "buff.ly",
    "cutt.ly", "rb.gy", "shorturl.at", "tiny.cc", "rebrand.ly", "s.id",
    "bit.do", "v.gd", "tr.im", "clk.im", "shorte.st",
}

PHISHING_KEYWORDS = [
    "login", "signin", "sign-in", "verify", "verification", "update", "secure",
    "security", "account", "suspend", "suspended", "blocked", "kyc", "pan",
    "aadhaar", "aadhar", "bank", "sbi", "hdfc", "icici", "axis", "kotak",
    "upi", "paytm", "phonepe", "gpay", "bhim", "npci", "refund", "cashback",
    "reward", "prize", "lottery", "winner", "free", "gift", "offer", "urgent",
    "password", "otp", "pin", "cvv", "wallet", "confirm", "billing", "invoice",
    "parcel", "customs", "police", "cbi", "court", "arrest", "job", "salary",
    "earn", "income", "bonus", "claim", "expire", "expired", "reactivate",
]

PROTECTED_BRANDS = [
    "sbi", "onlinesbi", "hdfcbank", "hdfc", "icicibank", "icici", "axisbank",
    "kotak", "pnb", "bob", "canarabank", "paytm", "phonepe", "googlepay", "gpay",
    "amazon", "flipkart", "netflix", "paypal", "microsoft", "apple", "google",
    "facebook", "instagram", "whatsapp", "npci", "uidai", "incometax", "epfindia",
    "indiapost", "irctc", "mygov", "cybercrime",
]

OFFICIAL_DOMAIN_ALLOWLIST = {
    "sbi.co.in", "onlinesbi.sbi", "hdfcbank.com", "icicibank.com", "axisbank.com",
    "kotak.com", "paytm.com", "phonepe.com", "pay.google.com", "google.com",
    "amazon.in", "amazon.com", "flipkart.com", "npci.org.in", "uidai.gov.in",
    "incometax.gov.in", "epfindia.gov.in", "indiapost.gov.in", "irctc.co.in",
    "cybercrime.gov.in", "mygov.in", "gov.in", "nic.in", "rbi.org.in",
    "github.com", "wikipedia.org", "youtube.com", "microsoft.com", "apple.com",
    "netflix.com", "paypal.com", "linkedin.com", "openai.com",
}

URL_FEATURE_NAMES = [
    "url_length",
    "hostname_length",
    "path_length",
    "query_length",
    "num_dots",
    "num_hyphens",
    "num_underscores",
    "num_slashes",
    "num_question_marks",
    "num_equals",
    "num_ampersands",
    "num_digits",
    "digit_ratio",
    "num_subdomains",
    "has_ip_address",
    "uses_https",
    "has_at_symbol",
    "has_double_slash_path",
    "has_percent_encoding",
    "has_punycode",
    "has_nonstandard_port",
    "is_url_shortener",
    "has_suspicious_tld",
    "suspicious_keyword_count",
    "hostname_entropy",
    "url_entropy",
    "brand_in_wrong_place",
    "hyphen_in_hostname",
]


def shannon_entropy(text: str) -> float:
    if not text:
        return 0.0
    counts = Counter(text)
    length = len(text)
    return -sum((c / length) * math.log2(c / length) for c in counts.values())


def normalize_url_input(raw_url: str) -> str:
    url = raw_url.strip()
    if not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", url):
        url = "http://" + url
    return url


def _is_ip_literal(hostname: str) -> bool:
    if not hostname:
        return False
    host = hostname.strip("[]")
    try:
        ipaddress.ip_address(host)
        return True
    except ValueError:
        # Check hex/octal obfuscated IPv4 like 0x7f.0.0.1
        if re.fullmatch(r"(?:0x[0-9a-fA-F]+|\d+)(?:\.(?:0x[0-9a-fA-F]+|\d+)){3}", host):
            return True
        return False


def _get_registered_domain(hostname: str) -> str:
    parts = hostname.lower().split(".")
    if len(parts) <= 2:
        return hostname.lower()
    # Handle common multi-part Indian/UK TLDs
    if len(parts) >= 3 and parts[-2] in {"co", "gov", "nic", "org", "ac", "net", "edu"} and len(parts[-1]) == 2:
        return ".".join(parts[-3:])
    return ".".join(parts[-2:])


def extract_url_features(raw_url: str) -> dict[str, Any]:
    """Extract purely lexical/structural features from a URL without fetching it."""
    normalized = normalize_url_input(raw_url)
    decoded = unquote(normalized)
    parsed = urlparse(normalized)
    hostname = (parsed.hostname or "").lower()
    path = parsed.path or ""
    query = parsed.query or ""
    full_lower = decoded.lower()

    url_length = len(normalized)
    hostname_length = len(hostname)
    path_length = len(path)
    query_length = len(query)
    num_dots = normalized.count(".")
    num_hyphens = normalized.count("-")
    num_underscores = normalized.count("_")
    num_slashes = path.count("/")
    num_question_marks = normalized.count("?")
    num_equals = normalized.count("=")
    num_ampersands = normalized.count("&")
    num_digits = sum(ch.isdigit() for ch in normalized)
    digit_ratio = num_digits / max(url_length, 1)

    has_ip = int(_is_ip_literal(hostname))
    uses_https = int(parsed.scheme.lower() == "https")
    has_at_symbol = int("@" in normalized)
    has_double_slash_path = int("//" in path)
    has_percent_encoding = int("%" in normalized and re.search(r"%[0-9a-fA-F]{2}", normalized) is not None)
    has_punycode = int("xn--" in hostname)
    has_nonstandard_port = int(parsed.port is not None and parsed.port not in (80, 443))

    registered_domain = _get_registered_domain(hostname) if hostname and not has_ip else hostname
    tld = hostname.rsplit(".", 1)[-1] if "." in hostname and not has_ip else ""

    if has_ip or not hostname:
        num_subdomains = 0
    else:
        reg_parts = registered_domain.split(".")
        host_parts = hostname.split(".")
        num_subdomains = max(0, len(host_parts) - len(reg_parts))
        if hostname.startswith("www.") and num_subdomains > 0:
            num_subdomains -= 1

    is_url_shortener = int(hostname in URL_SHORTENERS or registered_domain in URL_SHORTENERS)
    has_suspicious_tld = int(tld in SUSPICIOUS_TLDS)

    matched_keywords = [kw for kw in PHISHING_KEYWORDS if kw in full_lower]
    suspicious_keyword_count = len(matched_keywords)

    hostname_entropy = shannon_entropy(hostname)
    url_entropy = shannon_entropy(normalized)

    # Check if a well-known brand appears in subdomain/path or hyphenated lookalike domain
    is_official = registered_domain in OFFICIAL_DOMAIN_ALLOWLIST or any(
        registered_domain.endswith("." + allow) for allow in OFFICIAL_DOMAIN_ALLOWLIST
    )
    brand_spoof_matches = []
    if not is_official:
        for brand in PROTECTED_BRANDS:
            if len(brand) >= 4 and brand in hostname:
                brand_spoof_matches.append(brand)
            elif len(brand) >= 3 and re.search(rf"(^|[^a-z]){re.escape(brand)}([^a-z]|$)", full_lower):
                if brand not in ("bob", "pnb") or brand in hostname:
                    brand_spoof_matches.append(brand)
    brand_in_wrong_place = int(len(brand_spoof_matches) > 0)
    hyphen_in_hostname = hostname.count("-")

    return {
        "normalized_url": normalized,
        "scheme": parsed.scheme.lower(),
        "hostname": hostname,
        "registered_domain": registered_domain,
        "tld": tld,
        "is_official_domain": is_official,
        "matched_keywords": matched_keywords[:10],
        "brand_spoof_matches": sorted(set(brand_spoof_matches))[:5],
        "vector": {
            "url_length": url_length,
            "hostname_length": hostname_length,
            "path_length": path_length,
            "query_length": query_length,
            "num_dots": num_dots,
            "num_hyphens": num_hyphens,
            "num_underscores": num_underscores,
            "num_slashes": num_slashes,
            "num_question_marks": num_question_marks,
            "num_equals": num_equals,
            "num_ampersands": num_ampersands,
            "num_digits": num_digits,
            "digit_ratio": round(digit_ratio, 4),
            "num_subdomains": num_subdomains,
            "has_ip_address": has_ip,
            "uses_https": uses_https,
            "has_at_symbol": has_at_symbol,
            "has_double_slash_path": has_double_slash_path,
            "has_percent_encoding": has_percent_encoding,
            "has_punycode": has_punycode,
            "has_nonstandard_port": has_nonstandard_port,
            "is_url_shortener": is_url_shortener,
            "has_suspicious_tld": has_suspicious_tld,
            "suspicious_keyword_count": suspicious_keyword_count,
            "hostname_entropy": round(hostname_entropy, 4),
            "url_entropy": round(url_entropy, 4),
            "brand_in_wrong_place": brand_in_wrong_place,
            "hyphen_in_hostname": hyphen_in_hostname,
        },
    }


def url_feature_vector_list(feature_dict: dict[str, Any]) -> list[float]:
    vec = feature_dict["vector"]
    return [float(vec[name]) for name in URL_FEATURE_NAMES]


def clean_sms_text(text: str) -> str:
    """Normalize SMS text while preserving URL/currency/OTP signal tokens."""
    if not text:
        return ""
    text = text.strip()
    # Replace exact 4-8 digit OTPs so ML generalizes and never memorizes specific OTPs
    text = re.sub(r"\b\d{4,8}\b", " NUMTOKEN ", text)
    # Normalize URLs
    text = re.sub(r"https?://\S+|www\.\S+", " URLTOKEN ", text, flags=re.IGNORECASE)
    # Normalize phone numbers
    text = re.sub(r"(?:\+91[\s-]?)?[6-9]\d{9}", " PHONETOKEN ", text)
    # Collapse whitespace
    text = re.sub(r"\s+", " ", text).lower().strip()
    return text


def redact_sensitive_text(text: str) -> str:
    """Redact potential OTPs, card numbers, CVVs and Aadhaar-like sequences before DB storage."""
    if not text:
        return ""
    # Redact 12-16 digit card/Aadhaar-like numbers
    redacted = re.sub(r"\b(?:\d[ -]?){12,16}\b", "[REDACTED-NUMBER]", text)
    # Redact explicit OTP/PIN/CVV values (both adjacent like 'OTP: 123456' and natural phrasing like 'OTP for login is 123456')
    redacted = re.sub(
        r"(?i)(\b(?:otp|one[\s-]*time[\s-]*password|verification\s+code|pin|cvv|passcode)\b(?:.{0,35}?\b(?:is|was|:|=|-)\s*|\s+))(\d{3,8})\b",
        r"\1[REDACTED]",
        redacted,
    )
    return redacted
