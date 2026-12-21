from backend.app.core.exceptions import DependencyUnavailableError, RepositoryError
from backend.app.repositories.batch_repository import BatchRepository
from backend.app.repositories.email_repository import EmailRepository
from backend.app.repositories.prospect_repository import ProspectRepository
from backend.app.schemas.batch import BatchOptions, BatchResponse, BatchRowResult
from backend.app.utils.csv_parser import prospect_key, row_to_profile
from backend.app.workflows.single_generation import generate_and_save
from modules.ai_generator import AIConfigurationError, AIProviderError
from modules.profile_parser import parse_profile


def generate_row(data, options, settings, prospects, emails):
    profile = parse_profile(data)
    prospect = prospects.create({
        "name": profile.name or "Unknown", "email": profile.email or None,
        "job_title": profile.role or None, "company": profile.company or None,
        "industry": profile.industry or None,
        "profile_text": profile.profile_text or profile.personal_note or None,
    })
    draft = generate_and_save(
        profile_text=profile.display_text(), sender_context=options.sender_context,
        tone=options.tone, goal=options.goal, provider_id=options.provider,
        settings=settings, repository=emails, prospect_id=str(prospect["id"]),
    )
    return profile, prospect, draft


def process_row(number, data, seen, options, settings, prospects, emails):
    key = prospect_key(data)
    if key in seen:
        return BatchRowResult(row_number=number, status="failed", error_code="DUPLICATE_ROW"), None, None
    seen.add(key)
    try:
        profile, prospect, draft = generate_row(data, options, settings, prospects, emails)
        result = BatchRowResult(row_number=number, status="succeeded",
                                prospect_name=profile.name or profile.company, email_id=draft.id)
        return result, str(prospect["id"]), draft.id
    except ValueError:
        code = "INVALID_ROW"
    except (AIProviderError, AIConfigurationError):
        code = "PROVIDER_ERROR"
    except (DependencyUnavailableError, RepositoryError):
        code = "DATABASE_ERROR"
    return BatchRowResult(row_number=number, status="failed", error_code=code), None, None


def run_batch(frame, options: BatchOptions, settings, database, user_id: str) -> BatchResponse:
    batches = BatchRepository(database, user_id)
    prospects = ProspectRepository(database, user_id)
    emails = EmailRepository(database, user_id)
    batch_id = batches.create_job(len(frame))
    results = []
    seen = set()
    for number, (_, row) in enumerate(frame.iterrows(), start=2):
        result, prospect_id, email_id = process_row(
            number, row_to_profile(row), seen, options, settings, prospects, emails
        )
        batches.create_item(batch_id=batch_id, row_number=number, status=result.status,
                            prospect_id=prospect_id, email_id=email_id, error_code=result.error_code)
        results.append(result)
    succeeded = sum(row.status == "succeeded" for row in results)
    failed = len(results) - succeeded
    batches.finish_job(batch_id, succeeded, failed)
    return BatchResponse(batch_id=batch_id, total_rows=len(frame), succeeded=succeeded,
                         failed=failed, results=results)
