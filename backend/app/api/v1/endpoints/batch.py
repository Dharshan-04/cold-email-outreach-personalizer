from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from fastapi.responses import Response
from pydantic import ValidationError

from backend.app.core.config import AppSettings, get_app_settings
from backend.app.core.dependencies import get_database
from backend.app.core.exceptions import (
    DependencyUnavailableError,
    RepositoryError,
)
from backend.app.core.identity import AuthenticatedUser, get_current_user
from backend.app.providers.database.connection import SupabaseDataApi
from backend.app.repositories.batch_repository import BatchRepository
from backend.app.repositories.email_repository import EmailRepository
from backend.app.repositories.prospect_repository import ProspectRepository
from backend.app.schemas.batch import BatchOptions, BatchResponse, BatchRowResult
from backend.app.utils.csv_parser import parse_batch_csv, preview_batch_csv, prospect_key, row_to_profile
from backend.app.utils.exporter import emails_to_csv, failed_rows_to_csv
from backend.app.workflows.single_generation import generate_and_save
from modules.ai_generator import AIProviderError
from modules.profile_parser import parse_profile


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

    batches = BatchRepository(database, user.id)
    prospects = ProspectRepository(database, user.id)
    emails = EmailRepository(database, user.id)
    batch_id = batches.create_job(len(frame))
    results: list[BatchRowResult] = []
    successes = 0
    seen: set[tuple[str, ...]] = set()

    for row_number, (_, row) in enumerate(frame.iterrows(), start=2):
        data = row_to_profile(row)
        key = prospect_key(data)
        if key in seen:
            batches.create_item(batch_id=batch_id, row_number=row_number, status="failed", error_code="DUPLICATE_ROW")
            results.append(BatchRowResult(row_number=row_number, status="failed", error_code="DUPLICATE_ROW"))
            continue
        seen.add(key)
        try:
            profile = parse_profile(data)
            prospect_data = {
                "name": profile.name or "Unknown",
                "email": profile.email or None,
                "job_title": profile.role or None,
                "company": profile.company or None,
                "industry": profile.industry or None,
                "profile_text": profile.profile_text or profile.personal_note or None,
            }
            prospect = prospects.create(prospect_data)
            draft = generate_and_save(
                profile_text=profile.display_text(),
                sender_context=request.sender_context,
                tone=request.tone,
                goal=request.goal,
                provider_id=request.provider,
                settings=settings.providers,
                repository=emails,
                prospect_id=str(prospect["id"]),
            )
        except ValueError:
            batches.create_item(
                batch_id=batch_id,
                row_number=row_number,
                status="failed",
                error_code="INVALID_ROW",
            )
            results.append(
                BatchRowResult(row_number=row_number, status="failed", error_code="INVALID_ROW")
            )
            continue
        except AIProviderError:
            batches.create_item(
                batch_id=batch_id,
                row_number=row_number,
                status="failed",
                error_code="PROVIDER_ERROR",
            )
            results.append(
                BatchRowResult(row_number=row_number, status="failed", error_code="PROVIDER_ERROR")
            )
            continue

        batches.create_item(
            batch_id=batch_id,
            row_number=row_number,
            status="succeeded",
            prospect_id=str(prospect["id"]),
            email_id=draft.id,
        )
        results.append(
            BatchRowResult(
                row_number=row_number,
                status="succeeded",
                prospect_name=profile.name or profile.company,
                email_id=draft.id,
            )
        )
        successes += 1

    failures = len(frame) - successes
    batches.finish_job(batch_id, successes, failures)
    return BatchResponse(
        batch_id=batch_id,
        total_rows=len(frame),
        succeeded=successes,
        failed=failures,
        results=results,
    )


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
