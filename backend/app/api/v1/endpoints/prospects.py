from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status

from backend.app.core.dependencies import get_database
from backend.app.core.identity import AuthenticatedUser, get_current_user
from backend.app.providers.database.connection import SupabaseDataApi
from backend.app.repositories.prospect_repository import ProspectRepository
from backend.app.schemas.prospect import ProspectCreate


router = APIRouter(prefix="/prospects", tags=["prospects"])


@router.post("", status_code=status.HTTP_201_CREATED)
def create_prospect(
    request: ProspectCreate,
    user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    database: Annotated[SupabaseDataApi, Depends(get_database)],
) -> dict[str, object]:
    row = ProspectRepository(database, user.id).create(
        request.model_dump(exclude_none=True)
    )
    if not row:
        raise HTTPException(status_code=503, detail="Prospect could not be saved.")
    return row


@router.get("")
def list_prospects(
    user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    database: Annotated[SupabaseDataApi, Depends(get_database)],
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> dict[str, object]:
    rows = ProspectRepository(database, user.id).list(limit=limit, offset=offset)
    return {"items": rows, "limit": limit, "offset": offset}


@router.delete("/{prospect_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_prospect(
    prospect_id: str,
    user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    database: Annotated[SupabaseDataApi, Depends(get_database)],
) -> None:
    deleted = ProspectRepository(database, user.id).delete(prospect_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Prospect not found.")
