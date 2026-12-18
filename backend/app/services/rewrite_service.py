from backend.app.prompts.email_rewriting import build_prompt
from backend.app.providers.ai.factory import get_provider
from config.settings import Settings


def rewrite_draft(
    *,
    email_text: str,
    tone: str,
    instruction: str,
    provider_id: str,
    settings: Settings,
) -> tuple[str, str]:
    provider = get_provider(provider_id)
    prompt = build_prompt(email_text, tone, instruction)
    rewritten = provider.generate_text(settings, prompt).strip()
    if not rewritten:
        raise ValueError("The provider returned an empty rewrite.")
    return rewritten, getattr(settings, f"{provider_id}_model")
