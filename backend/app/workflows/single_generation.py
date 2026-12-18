from uuid import uuid4

from backend.app.repositories.email_repository import EmailRepository
from backend.app.core.exceptions import DependencyUnavailableError, RepositoryError
from backend.app.schemas.email import GeneratedEmail
from backend.app.services.generation_service import generate_draft
from config.settings import Settings


def generate_and_save(
    *,
    profile_text: str,
    sender_context: str,
    tone: str,
    goal: str,
    provider_id: str,
    settings: Settings,
    repository: EmailRepository,
    prospect_id: str | None = None,
    fallback_provider_id: str | None = None,
    campaign_id: str | None = None,
    preserve_on_save_failure: bool = False,
) -> GeneratedEmail:
    draft = generate_draft(
        profile_text=profile_text,
        sender_context=sender_context,
        tone=tone,
        goal=goal,
        provider_id=provider_id,
        settings=settings,
        fallback_provider_id=fallback_provider_id,
    )
    draft_id = str(uuid4())
    values = {
            "id": draft_id,
            "prospect_id": prospect_id,
            "campaign_id": campaign_id,
            "provider": draft.provider_metadata["provider"],
            "model": draft.provider_metadata["model"],
            "subject": draft.subject,
            "body": draft.email_body,
            "follow_up": draft.follow_up,
            "personalisation_points": draft.personalisation_points,
            "assumptions": draft.assumptions_or_missing_information,
        }
    try:
        saved = repository.create(values)
    except (DependencyUnavailableError, RepositoryError):
        if not preserve_on_save_failure:
            raise
        return draft.model_copy(update={"id": draft_id, "save_warning": "Draft generated but could not be saved. Retry saving."})
    return draft.model_copy(update={"id": str(saved.get("id", "")) or None})

