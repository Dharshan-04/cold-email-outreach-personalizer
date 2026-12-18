from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status

from backend.app.core.config import AppSettings, get_app_settings
from backend.app.core.dependencies import get_database
from backend.app.core.exceptions import DependencyUnavailableError, RepositoryError
from backend.app.core.identity import AuthenticatedUser, get_current_user
from backend.app.providers.database.connection import SupabaseDataApi
from backend.app.repositories.email_repository import EmailRepository
from backend.app.repositories.campaign_repository import CampaignRepository
from backend.app.repositories.scoring_repository import ScoringRepository
from backend.app.schemas.email import DraftSave, EmailUpdate, GeneratedEmail, RewriteRequest
from backend.app.schemas.scoring import EmailScore
from backend.app.services.rewrite_service import rewrite_draft
from backend.app.services.scoring_service import score_draft
from modules.ai_generator import AIConfigurationError, AIProviderError


router = APIRouter(prefix="/emails", tags=["emails"])


@router.post("", response_model=GeneratedEmail, status_code=201)
def save_draft(
    request: DraftSave,
    user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    database: Annotated[SupabaseDataApi, Depends(get_database)],
) -> GeneratedEmail:
    if request.campaign_id and not CampaignRepository(database, user.id).get(str(request.campaign_id)):
        raise HTTPException(status_code=404, detail="Campaign not found.")
    repository = EmailRepository(database, user.id)
    values = {"subject": request.subject, "body": request.email_body, "follow_up": request.follow_up,
              "provider": request.provider, "model": request.model,
              "personalisation_points": request.personalisation_points,
              "assumptions": request.assumptions_or_missing_information,
              "campaign_id": str(request.campaign_id) if request.campaign_id else None}
    existing = repository.get(str(request.id))
    if existing:
        repository.update(str(request.id), values)
    else:
        repository.create({**values, "id": str(request.id)})
    return GeneratedEmail(id=str(request.id), subject=request.subject, email_body=request.email_body,
        follow_up=request.follow_up, personalisation_points=request.personalisation_points,
        assumptions_or_missing_information=request.assumptions_or_missing_information,
        provider_metadata={"provider": request.provider, "model": request.model})


@router.get("")
def list_emails(
    user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    database: Annotated[SupabaseDataApi, Depends(get_database)],
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> dict[str, object]:
    rows = EmailRepository(database, user.id).list(limit=limit, offset=offset)
    return {"items": rows, "limit": limit, "offset": offset}


@router.get("/{email_id}")
def get_email(
    email_id: str,
    user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    database: Annotated[SupabaseDataApi, Depends(get_database)],
) -> dict[str, object]:
    row = EmailRepository(database, user.id).get(email_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Email not found.")
    return row


@router.patch("/{email_id}")
def update_email(
    email_id: str,
    request: EmailUpdate,
    user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    database: Annotated[SupabaseDataApi, Depends(get_database)],
) -> dict[str, object]:
    values = request.model_dump(exclude_none=True)
    if "email_body" in values:
        values["body"] = values.pop("email_body")
    if not values:
        raise HTTPException(status_code=422, detail="Provide at least one field to update.")
    row = EmailRepository(database, user.id).update(email_id, values)
    if row is None:
        raise HTTPException(status_code=404, detail="Email not found.")
    return row


@router.delete("/{email_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_email(
    email_id: str,
    user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    database: Annotated[SupabaseDataApi, Depends(get_database)],
) -> None:
    if not EmailRepository(database, user.id).delete(email_id):
        raise HTTPException(status_code=404, detail="Email not found.")


@router.post("/{email_id}/rewrite", response_model=GeneratedEmail, status_code=201)
def rewrite_email_endpoint(
    email_id: str,
    request: RewriteRequest,
    user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    settings: Annotated[AppSettings, Depends(get_app_settings)],
    database: Annotated[SupabaseDataApi, Depends(get_database)],
) -> GeneratedEmail:
    repository = EmailRepository(database, user.id)
    original = repository.get(email_id)
    if original is None:
        raise HTTPException(status_code=404, detail="Email not found.")
    original_text = (
        f"Subject: {original['subject']}\n\n"
        f"{original['body']}\n\nFollow-up:\n{original.get('follow_up', '')}"
    )
    try:
        rewritten, model = rewrite_draft(
            email_text=original_text,
            tone=request.tone,
            instruction=request.instruction,
            provider_id=request.provider,
            settings=settings.providers,
        )
    except AIConfigurationError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except AIProviderError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    saved = repository.create(
        {
            "provider": request.provider,
            "model": model,
            "subject": original["subject"],
            "body": rewritten,
            "follow_up": original.get("follow_up", ""),
            "parent_id": email_id,
        }
    )
    return GeneratedEmail(
        id=str(saved.get("id", "")) or None,
        subject=str(saved.get("subject", original["subject"])),
        email_body=rewritten,
        follow_up=str(saved.get("follow_up", original.get("follow_up", ""))),
        provider_metadata={"provider": request.provider, "model": model},
    )


@router.post("/{email_id}/quality-check", response_model=EmailScore, status_code=201)
def quality_check(
    email_id: str,
    user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    database: Annotated[SupabaseDataApi, Depends(get_database)],
) -> EmailScore:
    email = EmailRepository(database, user.id).get(email_id)
    if email is None:
        raise HTTPException(status_code=404, detail="Email not found.")
    score = score_draft(str(email["subject"]), str(email["body"]))
    try:
        ScoringRepository(database, user.id).create(
            email_id,
            score.model_dump(),
        )
    except (DependencyUnavailableError, RepositoryError) as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    return score
