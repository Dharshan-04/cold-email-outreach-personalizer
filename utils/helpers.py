"""Small reusable presentation helpers."""

from __future__ import annotations


def safe_text(value: object) -> str:
    """Convert values to text without leaking None or NaN."""

    if value is None:
        return ""
    text = str(value).strip()
    return "" if text.lower() in {"nan", "none"} else text
