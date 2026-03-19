"""Lightweight SQLite logging for detections and quiz answers."""

import os
import sqlite3
from datetime import datetime, timezone
from contextlib import contextmanager

DB_PATH = os.getenv("DB_PATH", "phishing_lab.db")


def _get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@contextmanager
def _cursor():
    conn = _get_conn()
    try:
        yield conn.cursor()
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    """Create tables if they don't exist."""
    with _cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS detections (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp   TEXT NOT NULL,
                subject     TEXT,
                sender      TEXT,
                body        TEXT,
                urls        TEXT,
                label       TEXT,
                score       REAL
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS quiz_answers (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp     TEXT NOT NULL,
                sample_id     INTEGER,
                user_answer   TEXT,
                true_label    TEXT,
                correct       INTEGER
            )
        """)


# ── Writes ─────────────────────────────────────────────────

def log_detection(subject: str, sender: str, body: str,
                  urls: str, label: str, score: float) -> None:
    with _cursor() as cur:
        cur.execute(
            "INSERT INTO detections (timestamp, subject, sender, body, urls, label, score) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (datetime.now(timezone.utc).isoformat(), subject, sender, body, urls, label, score),
        )


def log_quiz_answer(sample_id: int, user_answer: str,
                    true_label: str, correct: bool) -> None:
    with _cursor() as cur:
        cur.execute(
            "INSERT INTO quiz_answers (timestamp, sample_id, user_answer, true_label, correct) "
            "VALUES (?, ?, ?, ?, ?)",
            (datetime.now(timezone.utc).isoformat(), sample_id, user_answer, true_label,
             int(correct)),
        )


# ── Reads ──────────────────────────────────────────────────

def get_stats() -> dict:
    with _cursor() as cur:
        cur.execute("SELECT COUNT(*) AS cnt FROM detections")
        total_detections = cur.fetchone()["cnt"]

        cur.execute("SELECT COUNT(*) AS cnt FROM quiz_answers")
        total_quiz = cur.fetchone()["cnt"]

        cur.execute("SELECT COUNT(*) AS cnt FROM quiz_answers WHERE correct = 1")
        correct = cur.fetchone()["cnt"]

    accuracy = (correct / total_quiz * 100) if total_quiz > 0 else 0.0
    return {
        "total_detections": total_detections,
        "total_quiz_attempts": total_quiz,
        "quiz_accuracy_pct": round(accuracy, 1),
    }
