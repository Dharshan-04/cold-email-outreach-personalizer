from __future__ import annotations

from typing import Any

import httpx

from backend.app.core.config import AppSettings
from backend.app.core.exceptions import DependencyUnavailableError, RepositoryError
from backend.app.core.identity import AuthenticatedUser


class SupabaseDataApi:
    def __init__(self, settings: AppSettings, user: AuthenticatedUser) -> None:
        if not settings.supabase_url or not settings.supabase_publishable_key:
            raise DependencyUnavailableError("Database service is not configured.")
        self._base_url = f"{settings.supabase_url}/rest/v1"
        self._headers = {
            "apikey": settings.supabase_publishable_key,
            "Authorization": f"Bearer {user.access_token}",
            "Content-Type": "application/json",
        }

    def request(
        self,
        method: str,
        table: str,
        *,
        params: dict[str, str] | None = None,
        payload: dict[str, Any] | list[dict[str, Any]] | None = None,
        returning: bool = True,
        prefer: str | None = None,
    ) -> list[dict[str, Any]]:
        headers = dict(self._headers)
        headers["Prefer"] = prefer or (
            "return=representation" if returning else "return=minimal"
        )
        try:
            response = httpx.request(
                method,
                f"{self._base_url}/{table}",
                headers=headers,
                params=params,
                json=payload,
                timeout=15.0,
            )
        except httpx.RequestError as exc:
            raise DependencyUnavailableError("Database service is unavailable.") from exc

        if response.status_code in (401, 403):
            raise RepositoryError("Database rejected the authenticated operation.")
        if response.is_error:
            raise RepositoryError("Database operation failed.")
        if not response.content:
            return []
        try:
            result = response.json()
        except ValueError as exc:
            raise RepositoryError("Database returned an invalid response.") from exc
        if not isinstance(result, list):
            raise RepositoryError("Database returned an unexpected response.")
        return [row for row in result if isinstance(row, dict)]
