from unittest.mock import Mock, patch

import pytest

from backend.app.core.exceptions import DependencyUnavailableError
from backend.app.schemas.email import GeneratedEmail
from backend.app.workflows.single_generation import generate_and_save


def test_generated_draft_survives_database_failure():
    draft = GeneratedEmail(subject="Hello", email_body="Message", follow_up="Later",
                           provider_metadata={"provider": "groq", "model": "test"})
    repository = Mock()
    repository.create.side_effect = DependencyUnavailableError("offline")
    args = dict(profile_text="Profile", sender_context="", tone="Warm", goal="Meet",
                provider_id="groq", settings=None, repository=repository)
    with patch("backend.app.workflows.single_generation.generate_draft", return_value=draft):
        result = generate_and_save(**args, preserve_on_save_failure=True)
        assert result.id and result.save_warning
        assert result.email_body == "Message"
        with pytest.raises(DependencyUnavailableError):
            generate_and_save(**args)
