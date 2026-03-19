"""Integration tests for the FastAPI endpoints."""

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import init_db

client = TestClient(app)


# ── Detection ──────────────────────────────────────────────

def test_detect_phishing_email():
    resp = client.post("/api/detect", json={
        "subject": "URGENT: Your account has been compromised",
        "sender": "security@paypa1-support.xyz",
        "body": (
            "Your account has been suspended. Click here to verify "
            "your password immediately: http://paypa1-secure.xyz/verify"
        ),
        "urls": ["http://paypa1-secure.xyz/verify"],
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["label"] in ("phishing", "benign")
    assert 0.0 <= data["score"] <= 1.0
    assert isinstance(data["explanation"], str)
    assert isinstance(data["risk_factors"], list)


def test_detect_benign_email():
    resp = client.post("/api/detect", json={
        "subject": "Team Standup Notes",
        "sender": "sarah@company.com",
        "body": "Here are the notes from today's standup meeting.",
        "urls": [],
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["label"] in ("phishing", "benign")
    assert 0.0 <= data["score"] <= 1.0


def test_detect_missing_field():
    resp = client.post("/api/detect", json={
        "subject": "Test",
    })
    assert resp.status_code == 422  # validation error


# ── Quiz ───────────────────────────────────────────────────

def test_quiz_sample():
    resp = client.get("/api/quiz-sample")
    assert resp.status_code == 200
    data = resp.json()
    assert "id" in data
    assert "subject" in data
    assert "sender" in data
    assert "body" in data
    # Label should NOT be returned
    assert "label" not in data


def test_quiz_answer_correct():
    # Get a sample first
    sample_resp = client.get("/api/quiz-sample")
    sample = sample_resp.json()

    # We don't know the real label, but we can test the endpoint structure
    resp = client.post("/api/quiz-answer", json={
        "sample_id": sample["id"],
        "user_answer": "phishing",
    })
    assert resp.status_code == 200
    data = resp.json()
    assert "correct" in data
    assert "true_label" in data
    assert "explanation" in data
    assert "tip" in data
    assert data["true_label"] in ("phishing", "benign")


def test_quiz_answer_invalid_id():
    resp = client.post("/api/quiz-answer", json={
        "sample_id": 999999,
        "user_answer": "phishing",
    })
    assert resp.status_code == 404


# ── Stats ──────────────────────────────────────────────────

def test_stats():
    resp = client.get("/api/stats")
    assert resp.status_code == 200
    data = resp.json()
    assert "total_detections" in data
    assert "total_quiz_attempts" in data
    assert "quiz_accuracy_pct" in data
    assert isinstance(data["quiz_accuracy_pct"], (int, float))
