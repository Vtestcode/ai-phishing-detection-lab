"""Feature extraction and ML model (logistic regression) for phishing detection."""

import os
import re
import pickle
from typing import Dict, List, Tuple

import numpy as np

MODEL_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "phishing_model.pkl")

_model = None


# ── Feature extraction ─────────────────────────────────────

URGENCY_WORDS = [
    "urgent", "immediately", "act now", "expire", "suspend",
    "deadline", "hurry", "limited time", "right away", "asap",
]

CREDENTIAL_WORDS = [
    "password", "login", "credential", "ssn", "social security",
    "bank account", "credit card", "verify your", "confirm your",
    "update your", "enter your",
]

THREAT_WORDS = [
    "locked", "unauthorized", "unusual activity", "security alert",
    "compromised", "deactivated", "terminated", "closure",
]

SUSPICIOUS_TLDS = [".xyz", ".top", ".click", ".buzz", ".info", ".ru", ".tk", ".ml"]


def _count_matches(text: str, keywords: List[str]) -> int:
    lower = text.lower()
    return sum(1 for kw in keywords if kw in lower)


def extract_features(
    subject: str,
    sender: str,
    body: str,
    urls: List[str] | None = None,
) -> np.ndarray:
    """Return a 1‑D feature vector (12 features)."""
    urls = urls or []
    combined = f"{subject} {body}"

    # 1. Urgency word count
    urgency = _count_matches(combined, URGENCY_WORDS)

    # 2. Credential word count
    credentials = _count_matches(combined, CREDENTIAL_WORDS)

    # 3. Threat word count
    threats = _count_matches(combined, THREAT_WORDS)

    # 4. Number of URLs in body (regex)
    url_pattern = re.compile(r"https?://[^\s\"'>]+", re.IGNORECASE)
    body_urls = url_pattern.findall(body)
    n_body_urls = len(body_urls)

    # 5. Number of explicitly provided URLs
    n_explicit_urls = len(urls)

    # 6. Suspicious TLD in sender domain
    sender_domain = sender.split("@")[-1].lower() if "@" in sender else ""
    suspicious_sender = int(any(sender_domain.endswith(t) for t in SUSPICIOUS_TLDS))

    # 7. Suspicious TLD in any URL
    all_urls = body_urls + urls
    suspicious_url = int(
        any(
            any(u.lower().endswith(t) or f"{t}/" in u.lower() for t in SUSPICIOUS_TLDS)
            for u in all_urls
        )
    )

    # 8. Body length (chars)
    body_len = len(body)

    # 9. Subject length (chars)
    subject_len = len(subject)

    # 10. Contains HTML tags
    has_html = int(bool(re.search(r"<[a-zA-Z][^>]*>", body)))

    # 11. Exclamation / caps ratio in subject
    caps_ratio = (
        sum(1 for c in subject if c.isupper()) / max(len(subject), 1)
    )

    # 12. Number of dollar/money references
    money_refs = len(re.findall(r"\$[\d,]+\.?\d*", combined))

    return np.array([
        urgency, credentials, threats,
        n_body_urls, n_explicit_urls,
        suspicious_sender, suspicious_url,
        body_len, subject_len,
        has_html, caps_ratio, money_refs,
    ], dtype=float)


FEATURE_NAMES = [
    "urgency_count", "credential_count", "threat_count",
    "body_url_count", "explicit_url_count",
    "suspicious_sender_tld", "suspicious_url_tld",
    "body_length", "subject_length",
    "has_html", "subject_caps_ratio", "money_references",
]


# ── Model loading & prediction ─────────────────────────────

def load_model():
    global _model
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(
            f"Model file not found at {MODEL_PATH}. "
            "Run `python train_model.py` first."
        )
    with open(MODEL_PATH, "rb") as f:
        _model = pickle.load(f)


def predict(subject: str, sender: str, body: str,
            urls: List[str] | None = None) -> Tuple[str, float]:
    """Return (label, score).  score ∈ [0, 1] = probability of phishing."""
    global _model
    if _model is None:
        load_model()

    features = extract_features(subject, sender, body, urls).reshape(1, -1)
    proba = _model.predict_proba(features)[0]

    # Class index for "phishing"
    classes = list(_model.classes_)
    phish_idx = classes.index("phishing") if "phishing" in classes else 1
    score = float(proba[phish_idx])

    label = "phishing" if score >= 0.5 else "benign"
    return label, round(score, 4)
