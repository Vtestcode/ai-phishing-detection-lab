"""FastAPI entry point – phishing detection & awareness lab."""

import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from app.models import (
    DetectRequest, DetectResponse,
    QuizSampleOut, QuizAnswerRequest, QuizAnswerResponse,
    StatsResponse,
)
from app.ml import predict, load_model
from app.llm_mock import call_llm
from app.storage import init_db, log_detection, log_quiz_answer, get_stats
from app.quiz_data import get_random_sample, get_sample_by_id, TIPS


def env_flag(name: str, default: bool = False) -> bool:
    """Parse a boolean-like environment variable."""
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


# ── Lifespan (startup / shutdown) ─────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    load_model()
    yield


app = FastAPI(
    title="AI Phishing Detection & Awareness Lab",
    version="1.0.0",
    lifespan=lifespan,
)

# ── CORS (allow React dev server) ─────────────────────────
ALLOWED_ORIGINS = os.getenv(
    "CORS_ORIGINS",
    "http://localhost:5173,http://localhost:3000,http://localhost:5174"
).split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Detection endpoint ─────────────────────────────────────

@app.post("/api/detect", response_model=DetectResponse)
async def detect_phishing(req: DetectRequest):
    label, score = predict(req.subject, req.sender, req.body, req.urls)

    # Default explanation for clear-cut results
    if score >= 0.7:
        explanation = (
            "This email is highly likely to be a phishing attempt based on "
            "multiple strong indicators detected by the classifier."
        )
        risk_factors = []
        if score >= 0.7:
            risk_factors.append(f"High phishing probability: {score:.0%}")
    elif score <= 0.3:
        explanation = (
            "This email appears to be legitimate. No significant phishing "
            "indicators were detected."
        )
        risk_factors = ["No major phishing indicators detected."]
    else:
        explanation = ""
        risk_factors = []

    # Borderline → ask the mock LLM for a refined opinion
    if 0.3 < score < 0.7:
        label, explanation, risk_factors = call_llm(
            req.subject, req.sender, req.body, score,
        )

    # Log
    log_detection(
        subject=req.subject,
        sender=req.sender,
        body=req.body,
        urls=",".join(req.urls or []),
        label=label,
        score=score,
    )

    return DetectResponse(
        label=label,
        score=score,
        explanation=explanation,
        risk_factors=risk_factors,
    )


# ── Quiz endpoints ─────────────────────────────────────────

@app.get("/api/quiz-sample", response_model=QuizSampleOut)
async def quiz_sample():
    sample = get_random_sample()
    return QuizSampleOut(
        id=sample["id"],
        subject=sample["subject"],
        sender=sample["sender"],
        body=sample["body"],
    )


@app.post("/api/quiz-answer", response_model=QuizAnswerResponse)
async def quiz_answer(req: QuizAnswerRequest):
    sample = get_sample_by_id(req.sample_id)
    if sample is None:
        raise HTTPException(status_code=404, detail="Sample not found")

    true_label = sample["label"]
    correct = req.user_answer.strip().lower() == true_label

    log_quiz_answer(
        sample_id=req.sample_id,
        user_answer=req.user_answer,
        true_label=true_label,
        correct=correct,
    )

    return QuizAnswerResponse(
        correct=correct,
        true_label=true_label,
        explanation=TIPS.get(true_label, ""),
        tip=(
            "Great job! Trust your instincts and keep practicing."
            if correct
            else "Don't worry — recognizing phishing takes practice. "
                 "Look for urgency, credential requests, and suspicious domains."
        ),
    )


# ── Stats ──────────────────────────────────────────────────

@app.get("/api/stats", response_model=StatsResponse)
async def stats():
    return StatsResponse(**get_stats())


# ── Serve React static build (production) ──────────────────

STATIC_DIR = os.path.join(os.path.dirname(__file__), "..", "static")

if env_flag("SERVE_FRONTEND", default=False) and os.path.isdir(STATIC_DIR):
    # Serve static assets (JS, CSS, images)
    app.mount("/assets", StaticFiles(directory=os.path.join(STATIC_DIR, "assets")), name="assets")

    @app.get("/{full_path:path}")
    async def serve_spa(full_path: str):
        """Catch-all: serve index.html for client-side routing."""
        file_path = os.path.join(STATIC_DIR, full_path)
        if os.path.isfile(file_path):
            return FileResponse(file_path)
        return FileResponse(os.path.join(STATIC_DIR, "index.html"))
