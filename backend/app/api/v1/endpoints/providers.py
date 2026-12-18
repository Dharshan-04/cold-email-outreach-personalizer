from typing import Annotated

from fastapi import APIRouter, Depends

from backend.app.core.config import AppSettings, get_app_settings
from backend.app.providers.ai.model_catalog import configured_models


router = APIRouter(prefix="/providers", tags=["providers"])


@router.get("")
def list_providers(
    settings: Annotated[AppSettings, Depends(get_app_settings)],
) -> dict[str, list[dict[str, str | bool]]]:
    return {"providers": configured_models(settings)}
