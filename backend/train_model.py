#!/usr/bin/env python3
"""Train a simple logistic regression model on the sample email dataset.

Usage:
    cd backend
    python train_model.py

Produces: data/phishing_model.pkl  (a Pipeline with StandardScaler + LogisticRegression)
"""

import csv
import os
import pickle
import sys

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

# Allow imports from the app package
sys.path.insert(0, os.path.dirname(__file__))
from app.ml import extract_features, FEATURE_NAMES

DATA_PATH = os.path.join(os.path.dirname(__file__), "data", "sample_emails.csv")
MODEL_PATH = os.path.join(os.path.dirname(__file__), "data", "phishing_model.pkl")


def load_dataset():
    X, y = [], []
    with open(DATA_PATH, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            features = extract_features(
                subject=row["subject"],
                sender=row["sender"],
                body=row["body"],
            )
            X.append(features)
            y.append(row["label"].strip().lower())
    return np.array(X), np.array(y)


def main():
    print(f"Loading dataset from {DATA_PATH} ...")
    X, y = load_dataset()
    print(f"  Samples: {len(y)}  (phishing={sum(y == 'phishing')}, benign={sum(y == 'benign')})")
    print(f"  Features per sample: {X.shape[1]}  {FEATURE_NAMES}")

    print("\nTraining Pipeline (StandardScaler + LogisticRegression) ...")
    model = Pipeline([
        ("scaler", StandardScaler()),
        ("clf", LogisticRegression(max_iter=1000, C=1.0, random_state=42)),
    ])
    model.fit(X, y)

    # Cross-validation (leave-one-out style with small dataset)
    k = min(5, len(y))
    scores = cross_val_score(model, X, y, cv=k, scoring="accuracy")
    print(f"  {k}-fold CV accuracy: {scores.mean():.2%} (+/- {scores.std():.2%})")

    # Quick sanity check on a phishing example
    test_feats = extract_features(
        subject="URGENT: Verify your account now",
        sender="alert@bank-security.xyz",
        body="Your account is suspended. Click here to verify your password: http://fake.xyz/login",
    ).reshape(1, -1)
    proba = model.predict_proba(test_feats)[0]
    classes = list(model.classes_)
    phish_idx = classes.index("phishing")
    print(f"\n  Sanity check (phishing email): score={proba[phish_idx]:.4f} (should be > 0.5)")

    # Save
    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    with open(MODEL_PATH, "wb") as f:
        pickle.dump(model, f)
    print(f"\nModel saved to {MODEL_PATH}")


if __name__ == "__main__":
    main()
