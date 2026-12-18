from typing import Annotated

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
        return generate_and_save(
            profile_text=request.profile_text,
            sender_context=request.sender_context,
            tone=request.tone,
            goal=request.goal,
            provider_id=request.provider,
            settings=settings.providers,
            repository=repository,
        )
    except DependencyUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except AIProviderError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except RepositoryError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
