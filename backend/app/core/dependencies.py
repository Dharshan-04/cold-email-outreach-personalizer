from typing import Annotated

from fastapi import Depends

from backend.app.core.config import AppSettings, get_app_settings
from backend.app.core.identity import AuthenticatedUser, get_current_user
from backend.app.providers.database.connection import SupabaseDataApi


def get_database(
    user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    settings: Annotated[AppSettings, Depends(get_app_settings)],
) -> SupabaseDataApi:
    return SupabaseDataApi(settings, user)
