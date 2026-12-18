from backend.app.providers.ai.base import AIProvider
from backend.app.providers.ai.gemini import GeminiAdapter
from backend.app.providers.ai.groq import GroqAdapter
from backend.app.providers.ai.mistral import MistralAdapter
from backend.app.providers.ai.openai import OpenAIAdapter


_ADAPTERS: dict[str, type[AIProvider]] = {
    "openai": OpenAIAdapter,
    "mistral": MistralAdapter,
    "groq": GroqAdapter,
    "gemini": GeminiAdapter,
}


def get_provider(provider_id: str) -> AIProvider:
    try:
        adapter = _ADAPTERS[provider_id]
    except KeyError as exc:
        raise ValueError(f"Unsupported AI provider: {provider_id}") from exc
    return adapter()
