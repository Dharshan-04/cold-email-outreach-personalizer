from typing import Any

from backend.app.core.exceptions import RepositoryError
from backend.app.providers.database.connection import SupabaseDataApi


class CampaignRepository:
    def __init__(self, data_api: SupabaseDataApi, user_id: str) -> None:
        self._data_api = data_api
        self._user_id = user_id

    def create(self, values: dict[str, Any]) -> dict[str, Any]:
        rows = self._data_api.request(
            "POST",
            "campaigns",
            payload={**values, "user_id": self._user_id},
        )
        if not rows:
            raise RepositoryError("Database did not return the saved campaign.")
        return rows[0]

    def list(self) -> list[dict[str, Any]]:
        return self._data_api.request(
            "GET",
            "campaigns",
            params={
                "select": "*",
                "user_id": f"eq.{self._user_id}",
                "order": "created_at.desc",
            },
        )

    def get(self, campaign_id: str) -> dict[str, Any] | None:
        rows = self._data_api.request("GET", "campaigns", params={
            "select": "*", "id": f"eq.{campaign_id}", "user_id": f"eq.{self._user_id}", "limit": "1",
        })
        return rows[0] if rows else None

    def delete(self, campaign_id: str) -> bool:
        return bool(self._data_api.request("DELETE", "campaigns", params={
            "id": f"eq.{campaign_id}", "user_id": f"eq.{self._user_id}",
        }))
