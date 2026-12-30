"""Centralized Risk Assessment Engine & Explainable AI for CyberShield AI.

Combines genuine trained scikit-learn models (SMS Logistic Regression + Phishing URL model)
with transparent, documented rule-based indicators to produce:
- risk_score (0-100) and risk_level (LOW 0-29, MEDIUM 30-69, HIGH 70-100)
- model_confidence (0.0-1.0, clearly separated from risk_score!)
- prediction_label (fraud | suspicious | legitimate | uncertain)
- Exact Explainable AI indicators (TF-IDF token attributions + lexical URL features + scam patterns)
- Full bilingual explanations & recommendations in English and Telugu
"""

from __future__ import annotations

import json
import re
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional

import joblib
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.core.security import is_private_or_metadata_url
from app.services.scam_content import CATEGORY_LABELS, RECOMMENDATIONS
from app.services.threat_intel import check_url_threat_intel
from ml.feature_extractors import (
    URL_FEATURE_NAMES,
    clean_sms_text,
    extract_url_features,
    url_feature_vector_list,
)

MODELS_DIR = PROJECT_ROOT / "trained_models"

# Rule-based scam category pattern signatures (transparent & auditable)
SCAM_PATTERNS: dict[str, dict[str, Any]] = {
    "digital_arrest": {
        "weight": 42,
        "label_en": "Digital arrest / law-enforcement threat pattern",
        "label_te": "డిజిటల్ అరెస్ట్ / చట్ట అమలు సంస్థ బెదిరింపు సంకేతం",
        "patterns": [
            r"digital\s+arrest",
            r"\bcbi\b|\bncb\b|\bed\b|\btrai\b|enforcement\s+directorate|crime\s+branch",
            r"money\s+laundering|hawala|\bpmla\b|narcotics|drugs\s+seized",
            r"arrest\s+warrant|non[-\s]?bailable\s+warrant|court\s+summons|fir\s+filed",
            r"skype\s+video|whatsapp\s+video\s+call|supervision\s+account|safe\s+account",
            r"fedex\s+parcel|dhl\s+shipment|customs\s+department|customs\s+seized",
        ],
    },
    "fake_kyc": {
        "weight": 34,
        "label_en": "Fake KYC / account-expiry urgency pattern",
        "label_te": "నకిలీ KYC / ఖాతా గడువు అత్యవసర హెచ్చరిక సంకేతం",
        "patterns": [
            r"\bkyc\b.*(?:expire|expired|pending|update|block|blocked|suspend|frozen|incomplete|deactivat|reject)",
            r"(?:update|verify|complete).{0,20}\b(?:kyc|pan|aadhaar|aadhar)\b",
            r"electricity.{0,30}(?:disconnect|cut|unpaid\s+bill)",
            r"sim\s+(?:card\s+)?(?:will\s+be\s+)?blocked",
            r"anydesk|quicksupport|teamviewer",
            r"fastag.{0,20}(?:kyc|deactivat|block)",
        ],
    },
    "otp_scam": {
        "weight": 36,
        "label_en": "OTP / credential-sharing request",
        "label_te": "OTP / పాస్‌వర్డ్ అడిగే మోస సంకేతం",
        "patterns": [
            r"(?:share|send|tell|read\s+out|forward|reply\s+with|enter).{0,35}\b(?:otp|verification\s+code|cvv|atm\s+pin|upi\s+pin|password)\b",
            r"mistakenly\s+sent.{0,25}(?:otp|code)",
            r"cancel.{0,25}(?:renewal|transaction|charge).{0,35}(?:otp|code)",
        ],
    },
    "fake_job": {
        "weight": 30,
        "label_en": "Fake job / prepaid task scam pattern",
        "label_te": "నకిలీ ఉద్యోగ / ప్రీపెయిడ్ టాస్క్ మోస సంకేతం",
        "patterns": [
            r"work\s+from\s+home|\bwfh\b|part[-\s]?time\s+job",
            r"earn\s+(?:rs\.?|inr|₹)?\s*\d{3,6}\s*(?:daily|per\s+day|weekly)",
            r"liking\s+youtube|rating\s+hotels|google\s+maps\s+review",
            r"prepaid\s+tasks?|telegram\s+task|guaranteed\s+\d+%\s+commission",
            r"(?:registration|security|training|visa|laptop|id\s+card)\s+(?:fee|deposit)",
        ],
    },
    "bank_impersonation": {
        "weight": 28,
        "label_en": "Bank account suspension / credential phishing threat",
        "label_te": "బ్యాంక్ ఖాతా సస్పెన్షన్ / ఫిషింగ్ బెదిరింపు సంకేతం",
        "patterns": [
            r"(?:account|card|netbanking|yono|upi\s+access).{0,30}(?:suspend|suspended|blocked|frozen|deactivated|hold|locked)",
            r"reward\s+points?.{0,25}(?:expir|redeem|cash)",
            r"unauthorized\s+(?:login|transaction|debit)",
            r"limit\s+increased|credit\s+limit",
        ],
    },
    "lottery_scam": {
        "weight": 32,
        "label_en": "Lottery / prize / lucky-draw claim pattern",
        "label_te": "లాటరీ / బహుమతి / లక్కీ డ్రా మోస సంకేతం",
        "patterns": [
            r"\blottery\b|lucky\s+draw|lucky\s+winner|jackpot|mega\s+prize|\bkbc\b",
            r"(?:won|winner).{0,35}(?:rs\.?|inr|₹|lakhs?|crore|iphone|car|prize|cashback)",
            r"(?:processing|gst|delivery|registration|release|clearance)\s+(?:fee|tax|charge)",
        ],
    },
    "payment_scam": {
        "weight": 30,
        "label_en": "Suspicious payment / UPI collect trap",
        "label_te": "అనుమానాస్పద పేమెంట్ / UPI కలెక్ట్ ట్రాప్ సంకేతం",
        "patterns": [
            r"(?:enter|type).{0,20}(?:upi\s+)?pin.{0,25}(?:receive|get|credit|claim)",
            r"scan.{0,20}qr.{0,30}(?:receive|credit|refund|cashback|advance)",
            r"approve.{0,20}collect\s+request",
            r"double\s+returns?|guaranteed\s+\d+x\s+return|crypto\s+double",
            r"buy\s+\d+\s+amazon\s+gift\s+cards?",
        ],
    },
}

# Benign safety-advisory phrases (reduce false positives on RBI/NPCI/bank warning SMS!)
BENIGN_ADVISORY_PATTERNS = [
    r"never\s+share\s+(?:this\s+|your\s+)?otp",
    r"banks?\s+never\s+(?:call|ask|sms)",
    r"if\s+not\s+done\s+by\s+you,?\s+call\s+(?:[a-z]+\s+official\s+)?(?:helpline\s+)?1800",
    r"rbi\s+kehta\s+hai",
    r"npci\s+safety\s+tip",
    r"available\s+balance\s+is\s+(?:rs|inr|₹)",
    r"credited\s+to\s+your\s+.{0,15}by\s+(?:neft|imps|rtgs|salary)",
]

GENERIC_URGENCY_PATTERNS = [
    r"\burgent\b|\bimmediately\b|within\s+\d+\s+(?:hour|minute|hr|min)s?|today\s+only|final\s+warning|act\s+now|tonight",
]


def _classify_risk_level(score: int) -> str:
    if score >= 70:
        return "HIGH"
    if score >= 30:
        return "MEDIUM"
    return "LOW"


@dataclass
class AssessmentOutput:
    risk_score: int
    risk_level: str
    prediction_label: str
    scam_category: str
    model_confidence: float
    model_name: str
    is_uncertain: bool
    indicators: list[dict[str, Any]] = field(default_factory=list)
    explanation_en: str = ""
    explanation_te: str = ""
    recommendation_en: str = ""
    recommendation_te: str = ""
    inference_ms: float = 0.0
    suspicious_keywords: list[str] = field(default_factory=list)
    extracted_details: dict[str, Any] = field(default_factory=dict)


class RiskAssessmentEngine:
    """Loads trained scikit-learn models once at startup and serves predictions."""

    def __init__(self) -> None:
        self.sms_bundle: Optional[dict[str, Any]] = None
        self.url_bundle: Optional[dict[str, Any]] = None
        self.eval_report: Optional[dict[str, Any]] = None
        self.load_models()

    def load_models(self) -> None:
        sms_path = MODELS_DIR / "sms_fraud_model.joblib"
        url_path = MODELS_DIR / "phishing_url_model.joblib"
        report_path = MODELS_DIR / "evaluation_report.json"

        if sms_path.exists():
            self.sms_bundle = joblib.load(sms_path)
        if url_path.exists():
            self.url_bundle = joblib.load(url_path)
        if report_path.exists():
            try:
                self.eval_report = json.loads(report_path.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                self.eval_report = None

    @property
    def models_ready(self) -> dict[str, bool]:
        return {
            "sms_fraud_model": self.sms_bundle is not None,
            "phishing_url_model": self.url_bundle is not None,
        }

    def _explain_sms_tokens(self, clean_text: str, top_k: int = 6) -> list[tuple[str, float]]:
        """Extract exact linear TF-IDF * coefficient attributions for Explainable AI."""
        if not self.sms_bundle:
            return []
        pipe = self.sms_bundle["model"]
        tfidf = pipe.named_steps.get("tfidf")
        clf = pipe.named_steps.get("clf")
        if tfidf is None or clf is None or not hasattr(clf, "coef_"):
            return []

        vec = tfidf.transform([clean_text])
        feature_names = tfidf.get_feature_names_out()
        coefs = clf.coef_[0]
        row = vec.tocoo()
        contributions = []
        for col_idx, val in zip(row.col, row.data):
            contrib = float(val * coefs[col_idx])
            if contrib > 0.08:
                token = str(feature_names[col_idx])
                if token not in {"numtoken", "urltoken", "phonetoken"}:
                    contributions.append((token, round(contrib, 3)))
        contributions.sort(key=lambda x: x[1], reverse=True)
        return contributions[:top_k]

    def assess_sms(self, text: str) -> AssessmentOutput:
        t0 = time.perf_counter()
        raw_text = text.strip()
        cleaned = clean_sms_text(raw_text)
        lower_raw = raw_text.lower()

        indicators: list[dict[str, Any]] = []
        matched_categories: list[tuple[str, int, list[str]]] = []
        suspicious_keywords: list[str] = []

        # 1. ML model prediction
        ml_prob = 0.0
        model_name = "Rule-based fallback (ML model missing)"
        if self.sms_bundle:
            model = self.sms_bundle["model"]
            proba = model.predict_proba([cleaned])[0]
            ml_prob = float(proba[1])
            model_name = f"SMS {self.sms_bundle.get('algorithm', 'LogisticRegression')} v{self.sms_bundle.get('version', '1.0.0')}"

            for tok, weight in self._explain_sms_tokens(cleaned):
                suspicious_keywords.append(tok)
                indicators.append({
                    "type": "ml_feature",
                    "name": tok,
                    "weight": weight,
                    "severity": "high" if weight >= 0.45 else "medium",
                    "description_en": f"Suspicious phrase/token '{tok}' increased fraud likelihood (weight +{weight:.2f}).",
                    "description_te": f"అనుమానాస్పద పదం '{tok}' మోసం సంభావ్యతను పెంచింది (వెయిట్ +{weight:.2f}).",
                })

        # 2. Check benign safety advisory patterns (reduces false positives!)
        is_benign_advisory = any(re.search(pat, lower_raw) for pat in BENIGN_ADVISORY_PATTERNS)
        has_embedded_url = bool(re.search(r"https?://\S+|www\.\S+", lower_raw))

        # 3. Rule-based Indian scam category detection
        rule_boost = 0
        for cat, meta in SCAM_PATTERNS.items():
            hits = []
            for pat in meta["patterns"]:
                m = re.search(pat, lower_raw)
                if m:
                    hits.append(m.group(0))
            if hits:
                # Ignore benign OTP/bank warning messages that don't have links and explicitly warn "never share"
                if is_benign_advisory and not has_embedded_url and cat in ("otp_scam", "bank_impersonation", "payment_scam"):
                    continue
                matched_categories.append((cat, len(hits), hits))
                rule_boost += min(meta["weight"], meta["weight"] * (0.65 + 0.25 * len(hits)))
                suspicious_keywords.extend(hits[:3])
                indicators.append({
                    "type": "scam_pattern",
                    "name": cat,
                    "weight": round(float(min(meta["weight"], meta["weight"] * (0.65 + 0.25 * len(hits)))), 1),
                    "severity": "high",
                    "description_en": f"{meta['label_en']} (matched: {', '.join(hits[:2])}).",
                    "description_te": f"{meta['label_te']} (గుర్తించినవి: {', '.join(hits[:2])}).",
                })

        # 4. Check embedded URLs inside SMS using our lexical URL engine!
        embedded_urls = re.findall(r"https?://[^\s<>'\"]+|www\.[^\s<>'\"]+", raw_text, flags=re.IGNORECASE)
        url_max_risk = 0
        url_findings: list[dict[str, Any]] = []
        if embedded_urls:
            for u in embedded_urls[:3]:
                u_res = self.assess_url(u)
                url_max_risk = max(url_max_risk, u_res.risk_score)
                url_findings.append({"url": u, "risk_score": u_res.risk_score, "risk_level": u_res.risk_level})
                if u_res.risk_score >= 35:
                    indicators.append({
                        "type": "embedded_url",
                        "name": u[:80],
                        "weight": round(u_res.risk_score / 2.5, 1),
                        "severity": "high" if u_res.risk_score >= 70 else "medium",
                        "description_en": f"Embedded link scored {u_res.risk_score}/100 ({u_res.risk_level} risk).",
                        "description_te": f"సందేశంలోని లింక్ రిస్క్ స్కోర్ {u_res.risk_score}/100 ({u_res.risk_level}).",
                    })

        # 5. Urgency cue
        if any(re.search(pat, lower_raw) for pat in GENERIC_URGENCY_PATTERNS) and not is_benign_advisory:
            rule_boost += 8
            indicators.append({
                "type": "urgency",
                "name": "urgency_language",
                "weight": 8.0,
                "severity": "medium",
                "description_en": "Uses high-pressure urgency language to rush the user into acting without verifying.",
                "description_te": "తనిఖీ చేయకుండా వెంటనే స్పందించాలని అత్యవసర ఒత్తిడి భాషను ఉపయోగిస్తోంది.",
            })

        # 6. Combine ML probability + rule indicators into 0..100 risk_score
        # Notice: model_confidence is strictly derived from how decisive the ML probability is (max(p, 1-p))!
        ml_component = ml_prob * 70.0
        url_component = (url_max_risk * 0.35) if url_max_risk >= 40 else 0.0
        raw_score = ml_component + min(rule_boost, 50.0) + url_component
        if is_benign_advisory and not matched_categories and not has_embedded_url:
            raw_score = min(raw_score, 18.0)

        risk_score = int(round(max(0.0, min(100.0, raw_score))))
        risk_level = _classify_risk_level(risk_score)

        # Separate model confidence from risk score!
        model_confidence = round(float(max(ml_prob, 1.0 - ml_prob)), 3) if self.sms_bundle else 0.50
        # Flag uncertain if ML probability is right around 0.5 and no strong pattern matched
        is_uncertain = bool(
            self.sms_bundle is not None
            and 0.38 <= ml_prob <= 0.62
            and not matched_categories
            and url_max_risk < 50
            and len(cleaned.split()) < 40
        )

        # Pick scam category
        if matched_categories:
            matched_categories.sort(key=lambda x: x[1], reverse=True)
            scam_category = matched_categories[0][0]
        elif risk_level == "HIGH":
            scam_category = "spam_sms"
        elif is_uncertain:
            scam_category = "uncertain"
        elif risk_level == "MEDIUM":
            scam_category = "spam_sms"
        else:
            scam_category = "legitimate"

        if is_uncertain and risk_level != "HIGH":
            prediction_label = "uncertain"
        elif risk_level == "HIGH":
            prediction_label = "fraud"
        elif risk_level == "MEDIUM":
            prediction_label = "suspicious"
        else:
            prediction_label = "legitimate"

        cat_en = CATEGORY_LABELS.get(scam_category, CATEGORY_LABELS["spam_sms"])["en"]
        cat_te = CATEGORY_LABELS.get(scam_category, CATEGORY_LABELS["spam_sms"])["te"]

        # Deduplicate suspicious keywords
        dedup_kw = list(dict.fromkeys([k for k in suspicious_keywords if k]))[:12]

        # Build bilingual explanation
        if is_uncertain:
            explanation_en = (
                f"Model confidence is moderate ({model_confidence:.0%}) and no definitive scam signature was matched. "
                "This message is flagged as UNCERTAIN—please verify the sender independently before acting. "
                "AI predictions are probabilistic and cannot guarantee detection of every fraud."
            )
            explanation_te = (
                f"మోడల్ నమ్మకం మధ్యస్థంగా ఉంది ({model_confidence:.0%}) మరియు స్పష్టమైన మోస సంకేతం నిర్ధారించబడలేదు. "
                "ఈ సందేశం 'అనిశ్చితం'గా గుర్తించబడింది — స్పందించే ముందు పంపినవారిని స్వయంగా తనిఖీ చేయండి. "
                "AI అంచనాలు సంభావ్యత ఆధారితమైనవి మరియు ప్రతి మోసాన్ని ఖచ్చితంగా గుర్తిస్తాయని హామీ ఇవ్వలేవు."
            )
        elif risk_level == "HIGH":
            top_reasons_en = "; ".join(ind["description_en"] for ind in indicators[:3]) or "Multiple high-risk fraud indicators detected."
            top_reasons_te = "; ".join(ind["description_te"] for ind in indicators[:3]) or "అనేక అధిక-రిస్క్ మోస సంకేతాలు గుర్తించబడ్డాయి."
            explanation_en = (
                f"Classified as {cat_en} (Risk Score: {risk_score}/100, ML fraud probability: {ml_prob:.0%}, "
                f"Model confidence: {model_confidence:.0%}). Key signals: {top_reasons_en}"
            )
            explanation_te = (
                f"{cat_te} గా వర్గీకరించబడింది (రిస్క్ స్కోర్: {risk_score}/100, ML మోసం సంభావ్యత: {ml_prob:.0%}, "
                f"మోడల్ నమ్మకం: {model_confidence:.0%}). ముఖ్య సంకేతాలు: {top_reasons_te}"
            )
        elif risk_level == "MEDIUM":
            top_reasons_en = "; ".join(ind["description_en"] for ind in indicators[:2]) or "Some suspicious phrasing or urgency signals detected."
            top_reasons_te = "; ".join(ind["description_te"] for ind in indicators[:2]) or "కొన్ని అనుమానాస్పద పదాలు లేదా అత్యవసర సంకేతాలు గుర్తించబడ్డాయి."
            explanation_en = (
                f"Potentially suspicious ({cat_en}, Risk Score: {risk_score}/100, ML fraud probability: {ml_prob:.0%}, "
                f"Model confidence: {model_confidence:.0%}). Reasons: {top_reasons_en}"
            )
            explanation_te = (
                f"అనుమానాస్పద సందేశం ({cat_te}, రిస్క్ స్కోర్: {risk_score}/100, ML మోసం సంభావ్యత: {ml_prob:.0%}, "
                f"మోడల్ నమ్మకం: {model_confidence:.0%}). కారణాలు: {top_reasons_te}"
            )
        else:
            explanation_en = (
                f"Low fraud likelihood detected (Risk Score: {risk_score}/100, ML fraud probability: {ml_prob:.0%}, "
                f"Model confidence: {model_confidence:.0%}). No strong scam pattern was found, though AI predictions "
                "are probabilistic and cannot guarantee detection of every fraud."
            )
            explanation_te = (
                f"తక్కువ మోసం సంభావ్యత గుర్తించబడింది (రిస్క్ స్కోర్: {risk_score}/100, ML మోసం సంభావ్యత: {ml_prob:.0%}, "
                f"మోడల్ నమ్మకం: {model_confidence:.0%}). బలమైన మోస సంకేతాలు లేవు, అయినప్పటికీ AI అంచనాలు 100% హామీ ఇవ్వలేవు."
            )

        rec = RECOMMENDATIONS[risk_level]
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        return AssessmentOutput(
            risk_score=risk_score,
            risk_level=risk_level,
            prediction_label=prediction_label,
            scam_category=scam_category,
            model_confidence=model_confidence,
            model_name=model_name,
            is_uncertain=is_uncertain,
            indicators=indicators[:10],
            explanation_en=explanation_en,
            explanation_te=explanation_te,
            recommendation_en=rec["en"],
            recommendation_te=rec["te"],
            inference_ms=round(elapsed_ms, 2),
            suspicious_keywords=dedup_kw,
            extracted_details={"embedded_urls": url_findings, "ml_fraud_probability": round(ml_prob, 4)},
        )

    def assess_url(self, raw_url: str) -> AssessmentOutput:
        """Purely lexical/structural phishing URL detection. NEVER fetches the URL."""
        t0 = time.perf_counter()
        cleaned_url = raw_url.strip()
        is_private, private_reason = is_private_or_metadata_url(cleaned_url)
        feats = extract_url_features(cleaned_url)
        vec = feats["vector"]
        indicators: list[dict[str, Any]] = []
        rule_score = 0.0

        # ML prediction
        ml_prob = 0.0
        model_name = "Rule-based fallback (URL model missing)"
        if self.url_bundle:
            model = self.url_bundle["model"]
            x = np.array([url_feature_vector_list(feats)], dtype=np.float32)
            ml_prob = float(model.predict_proba(x)[0][1])
            model_name = f"URL {self.url_bundle.get('algorithm', 'RandomForest')} v{self.url_bundle.get('version', '1.0.0')}"

        # Explainable lexical feature flags
        if is_private:
            rule_score += 45
            indicators.append({
                "type": "ssrf_guard",
                "name": "private_or_metadata_target",
                "weight": 45.0,
                "severity": "high",
                "description_en": f"Unsafe internal/private network target blocked from fetching ({private_reason}).",
                "description_te": f"అసురక్షిత అంతర్గత/ప్రైవేట్ నెట్‌వర్క్ లింక్ ({private_reason}).",
            })

        if vec["has_ip_address"]:
            rule_score += 36
            indicators.append({
                "type": "url_feature",
                "name": "has_ip_address",
                "weight": 36.0,
                "severity": "high",
                "description_en": "URL uses a raw IP address instead of a legitimate domain name.",
                "description_te": "URL అసలు డొమైన్ పేరుకు బదులుగా నేరుగా IP అడ్రస్‌ను ఉపయోగిస్తోంది.",
            })

        if vec["brand_in_wrong_place"]:
            brands = ", ".join(feats["brand_spoof_matches"])
            rule_score += 42
            indicators.append({
                "type": "brand_spoof",
                "name": "brand_impersonation",
                "weight": 42.0,
                "severity": "high",
                "description_en": f"Trusted brand name ({brands}) appears on an unofficial domain ({feats['registered_domain']}).",
                "description_te": f"ప్రముఖ సంస్థ పేరు ({brands}) అనధికార డొమైన్ ({feats['registered_domain']}) లో కనిపిస్తోంది.",
            })

        if vec["has_suspicious_tld"]:
            rule_score += 22
            indicators.append({
                "type": "url_feature",
                "name": "has_suspicious_tld",
                "weight": 22.0,
                "severity": "medium",
                "description_en": f"Top-level domain '.{feats['tld']}' is frequently abused in phishing campaigns.",
                "description_te": f"'.{feats['tld']}' డొమైన్ ఎక్స్‌టెన్షన్ ఫిషింగ్ మోసాలలో తరచుగా ఉపయోగించబడుతుంది.",
            })

        if vec["is_url_shortener"]:
            rule_score += 24
            indicators.append({
                "type": "url_feature",
                "name": "is_url_shortener",
                "weight": 24.0,
                "severity": "medium",
                "description_en": f"Shortened URL ({feats['hostname']}) hides the final destination website.",
                "description_te": f"చిన్న URL ({feats['hostname']}) అసలు వెబ్‌సైట్ చిరునామాను దాచిపెడుతుంది.",
            })

        if vec["has_at_symbol"]:
            rule_score += 30
            indicators.append({
                "type": "url_feature",
                "name": "has_at_symbol",
                "weight": 30.0,
                "severity": "high",
                "description_en": "Contains '@' symbol which browsers can use to obscure the real host.",
                "description_te": "URLలో '@' చిహ్నం ఉంది; ఇది అసలు వెబ్‌సైట్ పేరును దాచడానికి వాడతారు.",
            })

        if vec["has_punycode"]:
            rule_score += 28
            indicators.append({
                "type": "url_feature",
                "name": "has_punycode",
                "weight": 28.0,
                "severity": "high",
                "description_en": "Uses Punycode ('xn--') encoding which can disguise lookalike characters.",
                "description_te": "మోసపూరిత అక్షరాలను దాచడానికి Punycode ('xn--') ఎన్‌కోడింగ్ ఉపయోగించబడింది.",
            })

        if vec["num_subdomains"] >= 3:
            rule_score += 18
            indicators.append({
                "type": "url_feature",
                "name": "excessive_subdomains",
                "weight": 18.0,
                "severity": "medium",
                "description_en": f"Unusually high number of subdomains ({vec['num_subdomains']}).",
                "description_te": f"అసాధారణంగా ఎక్కువ సబ్‌డొమైన్‌లు ({vec['num_subdomains']}) ఉన్నాయి.",
            })

        if not vec["uses_https"]:
            rule_score += 16
            indicators.append({
                "type": "url_feature",
                "name": "no_https",
                "weight": 16.0,
                "severity": "medium",
                "description_en": "Uses unencrypted HTTP instead of HTTPS.",
                "description_te": "సురక్షిత HTTPSకు బదులుగా అసురక్షిత HTTPని ఉపయోగిస్తోంది.",
            })

        if vec["suspicious_keyword_count"] >= 1 and not feats["is_official_domain"]:
            kws = ", ".join(feats["matched_keywords"][:5])
            kw_weight = min(26.0, 10.0 * vec["suspicious_keyword_count"])
            rule_score += kw_weight
            indicators.append({
                "type": "url_keyword",
                "name": "suspicious_keywords",
                "weight": kw_weight,
                "severity": "medium" if kw_weight < 20 else "high",
                "description_en": f"Contains sensitive phishing keywords: {kws}.",
                "description_te": f"అనుమానాస్పద ఫిషింగ్ పదాలు ఉన్నాయి: {kws}.",
            })

        if vec["url_length"] > 90:
            rule_score += 10
            indicators.append({
                "type": "url_feature",
                "name": "long_url",
                "weight": 10.0,
                "severity": "low",
                "description_en": f"Long URL ({vec['url_length']} characters), often used to hide parameters.",
                "description_te": f"చాలా పొడవైన URL ({vec['url_length']} అక్షరాలు).",
            })

        if vec["has_percent_encoding"]:
            rule_score += 10
            indicators.append({
                "type": "url_feature",
                "name": "has_percent_encoding",
                "weight": 10.0,
                "severity": "low",
                "description_en": "Contains percent-encoded characters that may obfuscate the path.",
                "description_te": "URLలో ఎన్‌కోడ్ చేయబడిన అక్షరాలు ఉన్నాయి.",
            })

        if vec["hyphen_in_hostname"] >= 2 and not feats["is_official_domain"]:
            rule_score += 14
            indicators.append({
                "type": "url_feature",
                "name": "multiple_hyphens",
                "weight": 14.0,
                "severity": "medium",
                "description_en": f"Hostname contains {vec['hyphen_in_hostname']} hyphens, common in spoofed domains.",
                "description_te": f"డొమైన్ పేరులో {vec['hyphen_in_hostname']} హైఫన్లు (-) ఉన్నాయి.",
            })

        # Official domain allowlist reduces false positives when clean HTTPS official site is submitted
        if feats["is_official_domain"] and not is_private and not vec["has_at_symbol"] and not vec["has_punycode"]:
            ml_prob = min(ml_prob, 0.12)
            rule_score = min(rule_score, 10.0)
            indicators.append({
                "type": "trust_signal",
                "name": "known_official_domain",
                "weight": 0.0,
                "severity": "low",
                "description_en": f"Domain '{feats['registered_domain']}' matches a known official/public domain list (still verify exact URL & HTTPS).",
                "description_te": f"'{feats['registered_domain']}' తెలిసిన అధికారిక డొమైన్ జాబితాలో ఉంది (అయినప్పటికీ పూర్తి URL మరియు HTTPS తనిఖీ చేయండి).",
            })

        # Optional Threat Intelligence lookup (Google Safe Browsing / VirusTotal when keys are configured)
        threat_intel = {"providers_configured": [], "malicious_flagged": False, "findings": []}
        if not is_private:
            threat_intel = check_url_threat_intel(feats["normalized_url"])
            for finding in threat_intel["findings"]:
                if finding["status"] == "flagged":
                    rule_score += 55.0
                    indicators.append({
                        "type": "threat_intel",
                        "name": finding["provider"].lower().replace(" ", "_"),
                        "weight": 55.0,
                        "severity": "high",
                        "description_en": f"{finding['provider']}: {finding['detail']}",
                        "description_te": f"{finding['provider']}: {finding['detail']}",
                    })

        # Combine ML probability (55%) + transparent lexical rules (max 75%)
        # Note: if strong spoofing/IP/brand-impersonation exists, HTTPS alone must NEVER mask it!
        combined = max(ml_prob * 65.0 + min(rule_score, 55.0), min(rule_score, 95.0))
        if threat_intel["malicious_flagged"]:
            combined = max(combined, 85.0)
        if feats["is_official_domain"] and not is_private and not threat_intel["malicious_flagged"]:
            combined = min(combined, 18.0)

        risk_score = int(round(max(0.0, min(100.0, combined))))
        risk_level = _classify_risk_level(risk_score)
        model_confidence = round(float(max(ml_prob, 1.0 - ml_prob)), 3) if self.url_bundle else 0.50

        is_uncertain = bool(
            self.url_bundle is not None
            and 0.40 <= ml_prob <= 0.60
            and rule_score < 20
            and not feats["is_official_domain"]
        )

        scam_category = "phishing_url" if risk_level in ("HIGH", "MEDIUM") else ("uncertain" if is_uncertain else "legitimate")
        prediction_label = (
            "fraud" if risk_level == "HIGH"
            else "suspicious" if risk_level == "MEDIUM"
            else "uncertain" if is_uncertain
            else "legitimate"
        )

        if risk_level == "HIGH":
            reasons_en = "; ".join(i["description_en"] for i in indicators[:3])
            reasons_te = "; ".join(i["description_te"] for i in indicators[:3])
            explanation_en = (
                f"High-risk phishing indicators found for '{feats['hostname']}' "
                f"(Risk Score: {risk_score}/100, ML phishing probability: {ml_prob:.0%}, "
                f"Model confidence: {model_confidence:.0%}). Key signals: {reasons_en} "
                "Safety note: CyberShield AI did NOT open or connect to this URL."
            )
            explanation_te = (
                f"'{feats['hostname']}' పై అధిక-రిస్క్ ఫిషింగ్ సంకేతాలు గుర్తించబడ్డాయి "
                f"(రిస్క్ స్కోర్: {risk_score}/100, ML ఫిషింగ్ సంభావ్యత: {ml_prob:.0%}, "
                f"మోడల్ నమ్మకం: {model_confidence:.0%}). ముఖ్య సంకేతాలు: {reasons_te} "
                "భద్రతా గమనిక: CyberShield AI ఈ లింక్‌ను తెరవలేదు."
            )
        elif risk_level == "MEDIUM":
            reasons_en = "; ".join(i["description_en"] for i in indicators[:2]) or "Unusual URL structure detected."
            reasons_te = "; ".join(i["description_te"] for i in indicators[:2]) or "అసాధారణ URL నిర్మాణం గుర్తించబడింది."
            explanation_en = (
                f"Potentially suspicious URL '{feats['hostname']}' "
                f"(Risk Score: {risk_score}/100, ML phishing probability: {ml_prob:.0%}, "
                f"Model confidence: {model_confidence:.0%}). Reasons: {reasons_en} "
                "CyberShield AI did NOT open this URL."
            )
            explanation_te = (
                f"అనుమానాస్పద URL '{feats['hostname']}' "
                f"(రిస్క్ స్కోర్: {risk_score}/100, ML ఫిషింగ్ సంభావ్యత: {ml_prob:.0%}, "
                f"మోడల్ నమ్మకం: {model_confidence:.0%}). కారణాలు: {reasons_te}"
            )
        else:
            explanation_en = (
                f"No strong phishing indicators found in the structure of '{feats['hostname']}' "
                f"(Risk Score: {risk_score}/100, ML phishing probability: {ml_prob:.0%}, "
                f"Model confidence: {model_confidence:.0%}). Note: Lexical analysis does not open the site "
                "and cannot guarantee safety against compromised websites."
            )
            explanation_te = (
                f"'{feats['hostname']}' నిర్మాణంలో బలమైన ఫిషింగ్ సంకేతాలు కనిపించలేదు "
                f"(రిస్క్ స్కోర్: {risk_score}/100, ML ఫిషింగ్ సంభావ్యత: {ml_prob:.0%}, "
                f"మోడల్ నమ్మకం: {model_confidence:.0%}). గమనిక: AI అంచనాలు 100% భద్రతకు హామీ ఇవ్వలేవు."
            )

        rec = RECOMMENDATIONS[risk_level]
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        return AssessmentOutput(
            risk_score=risk_score,
            risk_level=risk_level,
            prediction_label=prediction_label,
            scam_category=scam_category,
            model_confidence=model_confidence,
            model_name=model_name,
            is_uncertain=is_uncertain,
            indicators=indicators[:10],
            explanation_en=explanation_en,
            explanation_te=explanation_te,
            recommendation_en=rec["en"],
            recommendation_te=rec["te"],
            inference_ms=round(elapsed_ms, 2),
            suspicious_keywords=feats["matched_keywords"][:8],
            extracted_details={
                "normalized_url": feats["normalized_url"],
                "hostname": feats["hostname"],
                "registered_domain": feats["registered_domain"],
                "scheme": feats["scheme"],
                "uses_https": bool(vec["uses_https"]),
                "is_official_domain": feats["is_official_domain"],
                "url_fetched": False,
                "threat_intel": threat_intel,
                "ml_phishing_probability": round(ml_prob, 4),
                "lexical_features": vec,
            },
        )


_engine_instance: Optional[RiskAssessmentEngine] = None


def get_risk_engine() -> RiskAssessmentEngine:
    global _engine_instance
    if _engine_instance is None:
        _engine_instance = RiskAssessmentEngine()
    return _engine_instance
