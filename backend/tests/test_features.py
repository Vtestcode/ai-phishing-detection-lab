"""Unit tests for feature extraction (app.ml)."""

import numpy as np
import pytest
from app.ml import extract_features, FEATURE_NAMES


def test_feature_vector_length():
    """Feature vector should have the expected number of features."""
    feats = extract_features(
        subject="Test subject",
        sender="user@example.com",
        body="Hello world",
    )
    assert feats.shape == (len(FEATURE_NAMES),)


def test_urgency_features():
    """Urgency keywords should be counted."""
    feats = extract_features(
        subject="URGENT: Act now immediately",
        sender="alert@example.com",
        body="You must act immediately or your account will expire.",
    )
    # urgency_count is index 0
    assert feats[0] >= 3  # "urgent", "act now", "immediately", "expire"


def test_credential_features():
    """Credential/financial keywords should be counted."""
    feats = extract_features(
        subject="Verify your password",
        sender="admin@bank.com",
        body="Please enter your password and credit card to verify your account.",
    )
    # credential_count is index 1
    assert feats[1] >= 3  # "password", "credit card", "verify your"


def test_suspicious_sender_tld():
    """Suspicious TLD in sender domain should be flagged."""
    feats = extract_features(
        subject="Hello",
        sender="support@fake-bank.xyz",
        body="Nothing suspicious here.",
    )
    # suspicious_sender_tld is index 5
    assert feats[5] == 1.0


def test_benign_sender_tld():
    """Normal sender domain should not be flagged."""
    feats = extract_features(
        subject="Meeting tomorrow",
        sender="colleague@company.com",
        body="Let's sync up at 2 PM.",
    )
    assert feats[5] == 0.0


def test_url_counting():
    """URLs in body should be counted."""
    feats = extract_features(
        subject="Check this out",
        sender="news@example.com",
        body="Visit http://example.com and http://test.org for details.",
        urls=["http://extra.com"],
    )
    # body_url_count is index 3, explicit_url_count is index 4
    assert feats[3] == 2  # two URLs in body
    assert feats[4] == 1  # one explicit URL


def test_money_references():
    """Dollar amounts should be detected."""
    feats = extract_features(
        subject="You won $1,000",
        sender="promo@deal.com",
        body="Claim your $500.00 prize and a bonus $250!",
    )
    # money_references is index 11
    assert feats[11] >= 2


def test_html_detection():
    """HTML tags in body should be detected."""
    feats_html = extract_features(
        subject="Test",
        sender="a@b.com",
        body="<html><body><p>Hello</p></body></html>",
    )
    feats_plain = extract_features(
        subject="Test",
        sender="a@b.com",
        body="Hello world no HTML here",
    )
    # has_html is index 9
    assert feats_html[9] == 1.0
    assert feats_plain[9] == 0.0
