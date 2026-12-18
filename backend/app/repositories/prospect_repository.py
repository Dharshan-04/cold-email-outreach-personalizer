from typing import Any

from backend.app.core.exceptions import RepositoryError
from backend.app.providers.database.connection import SupabaseDataApi


class ProspectRepository:
    def __init__(self, data_api: SupabaseDataApi, user_id: str) -> None:
        self._data_api = data_api
        self._user_id = user_id

    def create(self, values: dict[str, Any]) -> dict[str, Any]:
        rows = self._data_api.request(
            "POST",
            "prospects",
            payload={**values, "user_id": self._user_id},
        )
        if not rows:
            raise RepositoryError("Database did not return the saved prospect.")
        return rows[0]

    def list(self, limit: int = 50, offset: int = 0) -> list[dict[str, Any]]:
        return self._data_api.request(
            "GET",
            "prospects",
            params={
                "select": "*",
                "user_id": f"eq.{self._user_id}",
                "order": "created_at.desc",
                "limit": str(limit),
                "offset": str(offset),
            },
        )

    def get(self, prospect_id: str) -> dict[str, Any] | None:
        rows = self._data_api.request(
            "GET",
            "prospects",
            params={
                "select": "*",
                "id": f"eq.{prospect_id}",
                "user_id": f"eq.{self._user_id}",
                "limit": "1",
            },
        )
        return rows[0] if rows else None

    def delete(self, prospect_id: str) -> bool:
        rows = self._data_api.request(
            "DELETE",
            "prospects",
            params={
                "id": f"eq.{prospect_id}",
                "user_id": f"eq.{self._user_id}",
            },
        )
        return bool(rows)
