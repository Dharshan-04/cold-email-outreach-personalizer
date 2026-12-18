from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

from config.settings import Settings as ProviderSettings
from config.settings import get_settings as get_provider_settings


@dataclass(frozen=True)
class AppSettings:
    environment: str
    cors_origins: tuple[str, ...]
    supabase_url: str
    supabase_publishable_key: str
    providers: ProviderSettings


def get_app_settings() -> AppSettings:
    load_dotenv()
    origins = tuple(
        origin.strip()
        for origin in os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")
        if origin.strip()
    )
    return AppSettings(
        environment=os.getenv("APP_ENV", "development").strip().lower(),
        cors_origins=origins,
        supabase_url=os.getenv("SUPABASE_URL", "").strip().rstrip("/"),
        supabase_publishable_key=os.getenv("SUPABASE_PUBLISHABLE_KEY", "").strip(),
        providers=get_provider_settings(),
    )
