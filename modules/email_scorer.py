"""Lightweight email quality evaluation without external AI calls."""

from __future__ import annotations

import re


def evaluate_email(subject: str, email_body: str) -> dict[str, object]:
    """Score clarity, personalization, brevity, and call-to-action quality."""

    text = f"{subject}\n{email_body}".strip()
    words = re.findall(r"\b[\w'-]+\b", text)
    score = 100
    issues: list[str] = []

    if not subject.strip():
        score -= 20
        issues.append("A clear subject line is missing.")
    if len(subject) > 80:
        score -= 10
        issues.append("The subject line is too long.")
    if len(words) > 180:
        score -= 15
        issues.append("The email is longer than a typical concise cold email.")
    if len(words) < 50:
        score -= 10
        issues.append("The email may be too brief to provide useful context.")
    if not re.search(r"\b(you|your)\b", email_body.lower()):
        score -= 10
        issues.append("Make the message more specific to the prospect.")

    cta = re.search(
        r"\b(book|schedule|call|conversation|meet|chat|demo|learn)\b",
        email_body.lower(),
    )
    if not cta:
        score -= 15
        issues.append("Add a low-pressure, specific call to action.")

    generic_phrases = (
        "hope this email finds you",
        "i wanted to reach out",
        "sir/madam",
        "[name]",
    )
    if any(phrase in text.lower() for phrase in generic_phrases):
        score -= 15
        issues.append("Replace generic wording or placeholders.")

    score = max(0, score)
    label = "Excellent" if score >= 85 else "Good" if score >= 70 else "Needs work"
    return {
        "score": score,
        "label": label,
        "issues": issues,
        "word_count": len(words),
    }
