"""Tests for AI email generation."""
"""Tests for AI response parsing."""

import pytest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from modules.ai_generator import AIProviderError, _extract_json, generate_with_openai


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


def test_extract_json_preserves_evidence():
    parsed = _extract_json(
        '{"subject":"Hello","email_body":"Draft","follow_up":"Follow up",'
        '"personalisation_points":["Works at Acme"],'
        '"assumptions_or_missing_information":["Role unknown"]}'
    )
    assert parsed["personalisation_points"] == ["Works at Acme"]
    assert parsed["assumptions_or_missing_information"] == ["Role unknown"]


def test_extract_json_rejects_null_fields():
    with pytest.raises(AIProviderError, match="invalid email field"):
        _extract_json('{"subject":null,"email_body":"Draft","follow_up":"Later"}')


def test_provider_errors_do_not_expose_sdk_details():
    settings = SimpleNamespace(openai_api_key="test-key")
    sdk = SimpleNamespace(OpenAI=Mock(side_effect=RuntimeError("sensitive detail")))
    with patch.dict("sys.modules", {"openai": sdk}):
        with pytest.raises(AIProviderError) as caught:
            generate_with_openai(settings, "prompt")
    assert "sensitive" not in str(caught.value)
