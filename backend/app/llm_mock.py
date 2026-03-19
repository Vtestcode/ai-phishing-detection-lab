"""Mock LLM function for borderline phishing scores.

Replace the body of `call_llm()` with a real API call (e.g., OpenAI,
Claude, etc.) when ready.  The interface stays the same.
"""

import os
from typing import List, Tuple

# Future: read from env
LLM_API_KEY = os.getenv("LLM_API_KEY", "")


def call_llm(
    subject: str,
    sender: str,
    body: str,
    current_score: float,
) -> Tuple[str, str, List[str]]:
    """Return (refined_label, explanation, risk_factors).

    This mock applies simple heuristic rules.  Swap it for a real
    LLM API call later—just keep the same return signature.
    """

    risk_factors: List[str] = []

    # ── Gather lightweight signals ──────────────────────────
    lower_body = body.lower()
    lower_subject = subject.lower()
    combined = lower_body + " " + lower_subject

    urgency_words = ["urgent", "immediately", "act now", "expire",
                     "suspended", "verify your", "confirm your"]
    credential_words = ["password", "login", "credential", "ssn",
                        "social security", "bank account", "credit card"]
    threat_words = ["locked", "unauthorized", "unusual activity",
                    "security alert", "compromised"]

    for w in urgency_words:
        if w in combined:
            risk_factors.append(f"Urgency language detected: '{w}'")
    for w in credential_words:
        if w in combined:
            risk_factors.append(f"Credential/financial keyword: '{w}'")
    for w in threat_words:
        if w in combined:
            risk_factors.append(f"Threat/fear language: '{w}'")

    # Check sender domain mismatch hints
    if sender:
        domain = sender.split("@")[-1].lower() if "@" in sender else ""
        suspicious_tlds = [".xyz", ".top", ".click", ".buzz", ".info", ".ru"]
        if any(domain.endswith(tld) for tld in suspicious_tlds):
            risk_factors.append(f"Suspicious sender TLD: {domain}")

    # ── Decide refined label ────────────────────────────────
    if len(risk_factors) >= 3 or current_score >= 0.55:
        refined_label = "phishing"
    elif len(risk_factors) == 0 and current_score <= 0.4:
        refined_label = "benign"
    else:
        refined_label = "phishing" if current_score >= 0.5 else "benign"

    # ── Build explanation ───────────────────────────────────
    if refined_label == "phishing":
        explanation = (
            "This email exhibits multiple phishing characteristics. "
            "It uses language designed to create urgency or fear, potentially "
            "attempting to trick the recipient into revealing sensitive information. "
            "The combination of these factors suggests this is a phishing attempt."
        )
    else:
        explanation = (
            "After deeper analysis, this email appears to be benign. "
            "While some elements initially seemed suspicious, the overall "
            "pattern is consistent with legitimate correspondence."
        )

    if not risk_factors:
        risk_factors.append("No strong phishing indicators detected.")

    return refined_label, explanation, risk_factors
