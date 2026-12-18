from backend.app.providers.ai._legacy_adapter import LegacyProviderAdapter


class OpenAIAdapter(LegacyProviderAdapter):
    provider_id = "openai"
