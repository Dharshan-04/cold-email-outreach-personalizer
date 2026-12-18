from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

from backend.app.core.dependencies import get_database
from backend.app.core.exceptions import RepositoryError
from backend.app.core.identity import AuthenticatedUser, get_current_user
from backend.app.providers.database.connection import SupabaseDataApi
from backend.app.repositories.settings_repository import SettingsRepository
from backend.app.schemas.settings import BrandSettings


router = APIRouter(prefix="/settings", tags=["settings"])


def brand_from_row(row: dict | None) -> BrandSettings:
    return BrandSettings.model_validate({
        key: value for key, value in (row or {}).items() if key in BrandSettings.model_fields
    })


@router.get("/brand-voice", response_model=BrandSettings)
def get_brand_voice(
    user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    database: Annotated[SupabaseDataApi, Depends(get_database)],
) -> BrandSettings:
    row = SettingsRepository(database, user.id).get_brand_settings()
    return brand_from_row(row)


@router.put("/brand-voice", response_model=BrandSettings)
def save_brand_voice(
    request: BrandSettings,
    user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    database: Annotated[SupabaseDataApi, Depends(get_database)],
) -> BrandSettings:
    try:
        row = SettingsRepository(database, user.id).save_brand_settings(
            request.model_dump()
        )
    except (RepositoryError, ValueError) as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    return brand_from_row(row)
