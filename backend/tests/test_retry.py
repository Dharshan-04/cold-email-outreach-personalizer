from unittest.mock import Mock, patch

import pytest

from backend.app.providers.ai.retry import generate_with_retry
from modules.ai_generator import AIProviderError


def test_retries_transient_errors():
    cause = RuntimeError()
    cause.status_code = 429
    error = AIProviderError("upstream failure")
    error.__cause__ = cause
    operation = Mock(side_effect=[error, "draft"])
    with patch("backend.app.providers.ai.retry.time.sleep") as sleep:
        assert generate_with_retry(operation) == "draft"
    assert operation.call_count == 2
    sleep.assert_called_once()


def test_does_not_retry_unknown_errors():
    operation = Mock(side_effect=AIProviderError("invalid request"))
    with pytest.raises(AIProviderError):
        generate_with_retry(operation)
    assert operation.call_count == 1
