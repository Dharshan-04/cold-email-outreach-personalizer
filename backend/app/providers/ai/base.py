from typing import Protocol

from config.settings import Settings


class AIProvider(Protocol):
    provider_id: str

    def generate_text(self, settings: Settings, prompt: str) -> str: ...
