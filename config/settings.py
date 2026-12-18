"""Environment-based application settings."""

from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    """Configured API credentials and model names."""

    openai_api_key: str
    mistral_api_key: str
    groq_api_key: str
    gemini_api_key: str
    ai_provider: str
    openai_model: str
    mistral_model: str
    groq_model: str
    gemini_model: str


def get_settings() -> Settings:
    """Load settings without exposing credentials in source code."""

    load_dotenv()
    return Settings(
        openai_api_key=os.getenv("OPENAI_API_KEY", "").strip(),
        mistral_api_key=os.getenv("MISTRAL_API_KEY", "").strip(),
        groq_api_key=os.getenv("GROQ_API_KEY", "").strip(),
        gemini_api_key=os.getenv("GEMINI_API_KEY", "").strip(),
        ai_provider=os.getenv("AI_PROVIDER", "groq").strip().lower(),
        openai_model=os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip(),
        mistral_model=os.getenv(
            "MISTRAL_MODEL", "mistral-small-latest"
        ).strip(),
        groq_model=os.getenv(
            "GROQ_MODEL", "llama-3.3-70b-versatile"
        ).strip(),
        gemini_model=os.getenv("GEMINI_MODEL", "gemini-2.0-flash").strip(),
    )
