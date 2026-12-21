from unittest.mock import patch

from backend.app.core.exceptions import DependencyUnavailableError
from backend.app.workflows.batch_generation import process_row
from modules.ai_generator import AIProviderError


def test_batch_row_failure_is_reported_and_duplicate_is_skipped():
    seen = set()
    data = {"name": "Lee", "company": "Acme", "role": "Lead"}
    with patch("backend.app.workflows.batch_generation.generate_row", side_effect=AIProviderError()):
        result, _, _ = process_row(2, data, seen, None, None, None, None)
        duplicate, _, _ = process_row(3, data, seen, None, None, None, None)
    assert result.error_code == "PROVIDER_ERROR"
    assert duplicate.error_code == "DUPLICATE_ROW"


def test_batch_row_database_error_is_reported():
    with patch("backend.app.workflows.batch_generation.generate_row", side_effect=DependencyUnavailableError()):
        result, _, _ = process_row(2, {"name": "Jo"}, set(), None, None, None, None)
    assert result.error_code == "DATABASE_ERROR"
