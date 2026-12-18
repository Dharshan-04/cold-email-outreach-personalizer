from backend.app.core.config import AppSettings


def configured_models(settings: AppSettings) -> list[dict[str, str | bool]]:
    providers = settings.providers
    catalog = (
        ("openai", providers.openai_model, providers.openai_api_key),
        ("mistral", providers.mistral_model, providers.mistral_api_key),
        ("groq", providers.groq_model, providers.groq_api_key),
        ("gemini", providers.gemini_model, providers.gemini_api_key),
    )
    return [
        {"id": provider, "model": model, "configured": bool(api_key)}
        for provider, model, api_key in catalog
    ]
