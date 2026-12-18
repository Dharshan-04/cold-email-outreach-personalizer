from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from backend.app.core.dependencies import get_database
from backend.app.core.exceptions import RepositoryError
from backend.app.core.identity import AuthenticatedUser, get_current_user
from backend.app.providers.database.connection import SupabaseDataApi
from backend.app.repositories.campaign_repository import CampaignRepository
from backend.app.schemas.campaign import CampaignCreate


router = APIRouter(prefix="/campaigns", tags=["campaigns"])


@router.post("", status_code=status.HTTP_201_CREATED)
def create_campaign(
    request: CampaignCreate,
    user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    database: Annotated[SupabaseDataApi, Depends(get_database)],
) -> dict[str, object]:
    try:
        return CampaignRepository(database, user.id).create(request.model_dump())
    except RepositoryError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@router.get("")
def list_campaigns(
    user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    database: Annotated[SupabaseDataApi, Depends(get_database)],
) -> dict[str, object]:
    return {"items": CampaignRepository(database, user.id).list()}


@router.delete("/{campaign_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_campaign(
    campaign_id: str,
    user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    database: Annotated[SupabaseDataApi, Depends(get_database)],
) -> None:
    if not CampaignRepository(database, user.id).delete(campaign_id):
        raise HTTPException(status_code=404, detail="Campaign not found.")
