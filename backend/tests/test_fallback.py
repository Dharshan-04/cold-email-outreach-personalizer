from unittest.mock import patch

import pytest

from backend.app.services.generation_service import generate_draft
from modules.ai_generator import AIProviderError


def test_fallback_requires_explicit_selection_and_transient_failure():
    cause = RuntimeError()
    cause.status_code = 503
    error = AIProviderError("unavailable")
    error.__cause__ = cause
    args = dict(profile_text="Profile", sender_context="", tone="Warm", goal="Meet", provider_id="groq", settings=None)
    with patch("backend.app.services.generation_service._generate_once", side_effect=[error, "draft"]) as generate:
        assert generate_draft(**args, fallback_provider_id="openai") == "draft"
        assert generate.call_args.kwargs["provider_id"] == "openai"
    with patch("backend.app.services.generation_service._generate_once", side_effect=error) as generate:
        with pytest.raises(AIProviderError):
            generate_draft(**args)
        assert generate.call_count == 1


def test_fallback_does_not_switch_on_invalid_request():
    with patch("backend.app.services.generation_service._generate_once", side_effect=AIProviderError("invalid")) as generate:
        with pytest.raises(AIProviderError):
            generate_draft(profile_text="Profile", sender_context="", tone="Warm", goal="Meet", provider_id="groq", settings=None, fallback_provider_id="openai")
        assert generate.call_count == 1
