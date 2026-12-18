from dataclasses import replace

from config.settings import Settings
from modules.ai_generator import generate_text


class LegacyProviderAdapter:
    provider_id: str

    def generate_text(self, settings: Settings, prompt: str) -> str:
        configured = replace(settings, ai_provider=self.provider_id)
        return generate_text(configured, prompt)
