from typing import Annotated
import json

from fastapi import APIRouter, Depends, HTTPException, status

from backend.app.core.config import AppSettings, get_app_settings
from backend.app.core.dependencies import get_database
from backend.app.core.exceptions import (
    DependencyUnavailableError,
    RepositoryError,
)
from backend.app.core.identity import AuthenticatedUser, get_current_user
from backend.app.providers.database.connection import SupabaseDataApi
from backend.app.repositories.email_repository import EmailRepository
from backend.app.repositories.campaign_repository import CampaignRepository
from backend.app.repositories.settings_repository import SettingsRepository
from backend.app.api.v1.endpoints.settings import brand_from_row
from backend.app.schemas.email import GeneratedEmail
from backend.app.schemas.generation import GenerationRequest
from backend.app.workflows.single_generation import generate_and_save
from modules.ai_generator import AIProviderError


router = APIRouter(prefix="/generation", tags=["generation"])


@router.post(
    "/emails",
    response_model=GeneratedEmail,
    status_code=status.HTTP_201_CREATED,
)
def generate_email_endpoint(
    request: GenerationRequest,
    user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    settings: Annotated[AppSettings, Depends(get_app_settings)],
    database: Annotated[SupabaseDataApi, Depends(get_database)],
) -> GeneratedEmail:
    repository = EmailRepository(database, user.id)
    try:
        if request.campaign_id and not CampaignRepository(database, user.id).get(str(request.campaign_id)):
            raise HTTPException(status_code=404, detail="Campaign not found.")
        sender_context = request.sender_context
        if request.use_brand_voice:
            brand = brand_from_row(SettingsRepository(database, user.id).get_brand_settings())
            sender_context += "\nSaved brand settings: " + json.dumps(brand.model_dump())
        return generate_and_save(
            profile_text=request.profile_text,
            sender_context=sender_context,
            tone=request.tone,
            goal=request.goal,
            provider_id=request.provider,
            settings=settings.providers,
            repository=repository,
            fallback_provider_id=request.fallback_provider,
            campaign_id=str(request.campaign_id) if request.campaign_id else None,
            preserve_on_save_failure=True,
        )
    except DependencyUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except AIProviderError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except RepositoryError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
