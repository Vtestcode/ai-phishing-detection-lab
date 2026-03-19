"""Pydantic models for request/response validation."""

from typing import List, Optional
from pydantic import BaseModel, EmailStr


# ── Detection ──────────────────────────────────────────────

class DetectRequest(BaseModel):
    subject: str
    sender: str  # email address
    body: str  # HTML or plain text
    urls: Optional[List[str]] = []


class DetectResponse(BaseModel):
    label: str  # "phishing" or "benign"
    score: float  # 0‑1
    explanation: str
    risk_factors: List[str]


# ── Quiz ───────────────────────────────────────────────────

class QuizSample(BaseModel):
    id: int
    subject: str
    sender: str
    body: str
    label: str  # hidden from the user until they answer


class QuizSampleOut(BaseModel):
    """What the user sees before answering (no label)."""
    id: int
    subject: str
    sender: str
    body: str


class QuizAnswerRequest(BaseModel):
    sample_id: int
    user_answer: str  # "phishing" or "benign"


class QuizAnswerResponse(BaseModel):
    correct: bool
    true_label: str
    explanation: str
    tip: str


# ── Stats ──────────────────────────────────────────────────

class StatsResponse(BaseModel):
    total_detections: int
    total_quiz_attempts: int
    quiz_accuracy_pct: float
