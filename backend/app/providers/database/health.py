from backend.app.core.config import AppSettings


def database_configured(settings: AppSettings) -> bool:
    return bool(settings.supabase_url and settings.supabase_publishable_key)
