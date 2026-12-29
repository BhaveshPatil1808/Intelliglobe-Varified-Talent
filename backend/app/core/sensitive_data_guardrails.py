
import re
from dataclasses import dataclass, field
from typing import List


@dataclass
class RiskAssessment:
    risk_level: str
    action: str
    detected_categories: List[str] = field(default_factory=list)
    message: str = ""


PATTERNS = {
    "password": [
        r"\bpassword\s*(?:is|:|=)\s*\S+",
        r"\bpasscode\s*(?:is|:|=)\s*\S+",
    ],
    "otp": [
        r"\botp\s*(?:is|:|=)\s*\d{4,8}\b",
        r"\bone[\s-]?time[\s-]?password\s*(?:is|:|=)\s*\d{4,8}\b",
    ],
    "api_secret": [
        r"\bapi[\s_-]?key\s*(?:is|:|=)\s*\S+",
        r"\bsecret[\s_-]?key\s*(?:is|:|=)\s*\S+",
    ],
    "payment_card": [
        r"\b(?:card|credit card|debit card)\s*(?:number|no\.?)?\s*(?:is|:|=)\s*\d[\d -]{11,18}\b",
        r"\bcvv\s*(?:is|:|=)\s*\d{3,4}\b",
    ],
    "bank_account": [
        r"\b(?:bank account|account number|account no\.?)\s*(?:is|:|=)\s*\d{8,20}\b",
    ],
    "aadhaar": [
        r"\b(?:aadhaar|aadhar)\s*(?:number|no\.?)?\s*(?:is|:|=)?\s*\d{4}[\s-]?\d{4}[\s-]?\d{4}\b",
    ],
    "pan": [
        r"\b(?:pan number|pan no\.?)\s*(?:is|:|=)?\s*[A-Z]{5}\d{4}[A-Z]\b",
    ],
}


HIGH_RISK = {
    "password",
    "otp",
    "api_secret",
    "payment_card",
    "bank_account",
}

MEDIUM_RISK = {
    "aadhaar",
    "pan",
}


def assess_sensitive_data(message: str) -> RiskAssessment:

    if not isinstance(message, str):
        return RiskAssessment(
            risk_level="HIGH",
            action="BLOCK",
            message="Invalid message format."
        )

    detected = []

    for category, patterns in PATTERNS.items():
        for pattern in patterns:
            if re.search(pattern, message, flags=re.IGNORECASE):
                detected.append(category)
                break

    if not detected:
        return RiskAssessment(
            risk_level="LOW",
            action="ALLOW",
            message="No supported sensitive-data pattern detected."
        )

    detected = sorted(set(detected))

    if HIGH_RISK.intersection(detected):
        return RiskAssessment(
            risk_level="HIGH",
            action="BLOCK",
            detected_categories=detected,
            message=(
                "Your message appears to contain sensitive credentials "
                "or financial information. Please do not share passwords, "
                "OTPs, API keys, or banking details."
            )
        )

    if MEDIUM_RISK.intersection(detected):
        return RiskAssessment(
            risk_level="MEDIUM",
            action="WARN",
            detected_categories=detected,
            message=(
                "Your message may contain government identification "
                "information. Please use the platform's designated "
                "secure document submission process instead of chat."
            )
        )

    return RiskAssessment(
        risk_level="LOW",
        action="ALLOW",
        detected_categories=detected
    )
