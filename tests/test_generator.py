"""Tests for AI email generation."""
"""Tests for AI response parsing."""

import pytest

from modules.ai_generator import AIProviderError, _extract_json


def test_extract_json_accepts_structured_response():
    text = (
        '{"subject":"Quick idea","email_body":"Hello Jordan,",'
        '"follow_up":"Following up."}'
    )
    parsed = _extract_json(text)

    assert parsed["subject"] == "Quick idea"
    assert parsed["follow_up"] == "Following up."


def test_extract_json_rejects_malformed_response():
    with pytest.raises(AIProviderError, match="malformed"):
        _extract_json("not json")
