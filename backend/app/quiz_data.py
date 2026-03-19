"""Hard-coded quiz email samples (mix of phishing and benign).

These are also used as the training dataset via data/sample_emails.csv.
At runtime, quiz samples are loaded from the CSV so there's one source of truth.
"""

import csv
import os
import random
from typing import List, Dict, Optional

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
CSV_PATH = os.path.join(DATA_DIR, "sample_emails.csv")

_samples: List[Dict] = []


def _load_samples() -> List[Dict]:
    global _samples
    if _samples:
        return _samples
    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        _samples = [
            {
                "id": idx,
                "subject": row["subject"],
                "sender": row["sender"],
                "body": row["body"],
                "label": row["label"].strip().lower(),
            }
            for idx, row in enumerate(reader)
        ]
    return _samples


def get_random_sample() -> Dict:
    samples = _load_samples()
    return random.choice(samples)


def get_sample_by_id(sample_id: int) -> Optional[Dict]:
    samples = _load_samples()
    for s in samples:
        if s["id"] == sample_id:
            return s
    return None


# ── Explanations / tips keyed by label ─────────────────────

TIPS = {
    "phishing": (
        "This email contains classic phishing indicators such as urgent language, "
        "requests for credentials, or suspicious sender domains. Always verify the "
        "sender address carefully and never click links from untrusted sources."
    ),
    "benign": (
        "This email appears legitimate. It comes from a recognizable domain, uses "
        "professional language, and does not pressure you into immediate action. "
        "Still, always verify unexpected requests through a secondary channel."
    ),
}
