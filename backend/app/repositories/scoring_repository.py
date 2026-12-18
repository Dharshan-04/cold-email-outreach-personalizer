from typing import Any

from backend.app.providers.database.connection import SupabaseDataApi


class ScoringRepository:
    def __init__(self, data_api: SupabaseDataApi, user_id: str) -> None:
        self._data_api = data_api
        self._user_id = user_id

    def create(self, email_id: str, rubric: dict[str, Any]) -> dict[str, Any]:
        rows = self._data_api.request(
            "POST",
            "email_scores",
            payload={
                "user_id": self._user_id,
                "generated_email_id": email_id,
                "rubric": rubric,
                "total_score": rubric["score"],
                "suggestions": rubric["issues"],
            },
        )
        return rows[0] if rows else {}
