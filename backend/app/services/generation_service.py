from backend.app.core.exceptions import DependencyUnavailableError
from backend.app.providers.ai.factory import get_provider
from backend.app.providers.ai.retry import generate_with_retry, is_transient
from backend.app.schemas.email import GeneratedEmail
from config.settings import Settings
from modules.ai_generator import AIConfigurationError, AIProviderError, _extract_json
from modules.profile_parser import parse_profile

from backend.app.prompts.email_generation import build_prompt


def _generate_once(
    *,
    profile_text: str,
    sender_context: str,
    tone: str,
    goal: str,
    provider_id: str,
    settings: Settings,
) -> GeneratedEmail:
    profile = parse_profile(profile_text)
    prompt = build_prompt(profile, tone, goal, sender_context)
    adapter = get_provider(provider_id)
    try:
        payload = _extract_json(
            generate_with_retry(lambda: adapter.generate_text(settings, prompt))
        )
    except AIConfigurationError as exc:
        raise DependencyUnavailableError(str(exc)) from exc
    except AIProviderError:
        raise
    model = getattr(settings, f"{provider_id}_model")
    return GeneratedEmail(
        **payload,
        provider_metadata={"provider": provider_id, "model": model},
    )


def generate_draft(*, profile_text: str, sender_context: str, tone: str,
                   goal: str, provider_id: str, settings: Settings,
                   fallback_provider_id: str | None = None) -> GeneratedEmail:
    """Use an explicitly selected fallback only after a transient failure."""
    arguments = dict(profile_text=profile_text, sender_context=sender_context,
                     tone=tone, goal=goal, settings=settings)
    try:
        return _generate_once(**arguments, provider_id=provider_id)
    except AIProviderError as exc:
        if not fallback_provider_id or fallback_provider_id == provider_id or not is_transient(exc):
            raise
        return _generate_once(**arguments, provider_id=fallback_provider_id)
