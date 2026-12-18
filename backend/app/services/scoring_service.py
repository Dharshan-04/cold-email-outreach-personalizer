from modules.email_scorer import evaluate_email

from backend.app.schemas.scoring import EmailScore


def score_draft(subject: str, body: str) -> EmailScore:
    return EmailScore.model_validate(evaluate_email(subject, body))
