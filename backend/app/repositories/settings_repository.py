from typing import Any

from backend.app.providers.database.connection import SupabaseDataApi


class SettingsRepository:
    def __init__(self, data_api: SupabaseDataApi, user_id: str) -> None:
        self._data_api = data_api
        self._user_id = user_id

    def get_brand_settings(self) -> dict[str, Any] | None:
        rows = self._data_api.request(
            "GET",
            "brand_settings",
            params={"select": "*", "user_id": f"eq.{self._user_id}", "limit": "1"},
        )
        return rows[0] if rows else None

    def save_brand_settings(self, values: dict[str, Any]) -> dict[str, Any]:
        rows = self._data_api.request(
            "POST",
            "brand_settings",
            params={"on_conflict": "user_id"},
            payload={**values, "user_id": self._user_id},
            prefer="resolution=merge-duplicates,return=representation",
        )
        if not rows:
            raise ValueError("Brand settings could not be saved.")
        return rows[0]
