from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from fastapi.responses import Response
from pydantic import ValidationError

from backend.app.core.config import AppSettings, get_app_settings
from backend.app.core.dependencies import get_database
from backend.app.core.identity import AuthenticatedUser, get_current_user
from backend.app.providers.database.connection import SupabaseDataApi
from backend.app.repositories.batch_repository import BatchRepository
from backend.app.schemas.batch import BatchOptions, BatchResponse
from backend.app.utils.csv_parser import parse_batch_csv, preview_batch_csv
from backend.app.utils.exporter import emails_to_csv, failed_rows_to_csv
from backend.app.workflows.batch_generation import run_batch


router = APIRouter(prefix="/batches", tags=["batches"])


@router.post("/preview")
def preview_batch(
    file: Annotated[UploadFile, File()],
    user: Annotated[AuthenticatedUser, Depends(get_current_user)],
) -> dict[str, object]:
    try:
        return preview_batch_csv(file.filename or "", file.file.read(1_000_001))
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.post("", response_model=BatchResponse, status_code=status.HTTP_201_CREATED)
def process_batch(
    file: Annotated[UploadFile, File()],
    user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    settings: Annotated[AppSettings, Depends(get_app_settings)],
    database: Annotated[SupabaseDataApi, Depends(get_database)],
    tone: Annotated[str, Form()] = "Professional",
    goal: Annotated[str, Form()] = "Start a conversation",
    provider: Annotated[str, Form()] = "groq",
    sender_context: Annotated[str, Form()] = "",
) -> BatchResponse:
    try:
        request = BatchOptions(
            tone=tone,
            goal=goal,
            provider=provider,
            sender_context=sender_context,
        )
        content = file.file.read(1_000_001)
        frame = parse_batch_csv(file.filename or "", content)
    except (ValueError, ValidationError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    if not getattr(settings.providers, f"{request.provider}_api_key"):
        raise HTTPException(
            status_code=503,
            detail=f"{request.provider} is not configured.",
        )

    return run_batch(frame, request, settings.providers, database, user.id)


@router.get("/{batch_id}")
def get_batch(
    batch_id: str,
    user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    database: Annotated[SupabaseDataApi, Depends(get_database)],
) -> dict[str, object]:
    batches = BatchRepository(database, user.id)
    job = batches.get_job(batch_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Batch not found.")
    return {"job": job, "items": batches.list_items(batch_id)}


@router.get("/{batch_id}/export")
def export_batch(
    batch_id: str,
    user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    database: Annotated[SupabaseDataApi, Depends(get_database)],
) -> Response:
    batches = BatchRepository(database, user.id)
    if batches.get_job(batch_id) is None:
        raise HTTPException(status_code=404, detail="Batch not found.")
    items = batches.list_items(batch_id)
    email_ids = [
        str(item["generated_email_id"])
        for item in items
        if item.get("status") == "succeeded" and item.get("generated_email_id")
    ]
    csv_data = emails_to_csv(batches.get_emails(email_ids))
    return Response(
        content=csv_data,
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="batch-{batch_id}.csv"'},
    )


@router.get("/{batch_id}/failures")
def export_failures(
    batch_id: str,
    user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    database: Annotated[SupabaseDataApi, Depends(get_database)],
) -> Response:
    batches = BatchRepository(database, user.id)
    if batches.get_job(batch_id) is None:
        raise HTTPException(status_code=404, detail="Batch not found.")
    return Response(content=failed_rows_to_csv(batches.list_items(batch_id)), media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="batch-failures.csv"'})
