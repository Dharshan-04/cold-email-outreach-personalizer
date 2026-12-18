from typing import Any

from backend.app.core.exceptions import RepositoryError
from backend.app.providers.database.connection import SupabaseDataApi


class EmailRepository:
    def __init__(self, data_api: SupabaseDataApi, user_id: str) -> None:
        self._data_api = data_api
        self._user_id = user_id

    def create(self, values: dict[str, Any]) -> dict[str, Any]:
        rows = self._data_api.request(
            "POST",
            "generated_emails",
            payload={**values, "user_id": self._user_id},
        )
        if not rows:
            raise RepositoryError("Database did not return the saved email.")
        return rows[0]

    def list(self, limit: int = 50, offset: int = 0) -> list[dict[str, Any]]:
        return self._data_api.request(
            "GET",
            "generated_emails",
            params={
                "select": "*",
                "user_id": f"eq.{self._user_id}",
                "order": "created_at.desc",
                "limit": str(limit),
                "offset": str(offset),
            },
        )

    def get(self, email_id: str) -> dict[str, Any] | None:
        rows = self._data_api.request(
            "GET",
            "generated_emails",
            params={
                "select": "*",
                "id": f"eq.{email_id}",
                "user_id": f"eq.{self._user_id}",
                "limit": "1",
            },
        )
        return rows[0] if rows else None

    def update(self, email_id: str, values: dict[str, Any]) -> dict[str, Any] | None:
        rows = self._data_api.request(
            "PATCH",
            "generated_emails",
            params={
                "id": f"eq.{email_id}",
                "user_id": f"eq.{self._user_id}",
            },
            payload=values,
        )
        return rows[0] if rows else None

    def delete(self, email_id: str) -> bool:
        rows = self._data_api.request(
            "DELETE",
            "generated_emails",
            params={
                "id": f"eq.{email_id}",
                "user_id": f"eq.{self._user_id}",
            },
        )
        return bool(rows)
