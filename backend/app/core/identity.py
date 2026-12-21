from __future__ import annotations

from typing import Annotated

import httpx
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from backend.app.core.config import AppSettings, get_app_settings


class AuthenticatedUser:
    def __init__(self, user_id: str, access_token: str, email: str | None) -> None:
        self.id = user_id
        self.email = email
        self.access_token = access_token


bearer_scheme = HTTPBearer(auto_error=False)


def verify_token(token: str, settings: AppSettings) -> httpx.Response:
    if not settings.supabase_url or not settings.supabase_publishable_key:
        raise HTTPException(503, "Authentication service is not configured.")
    try:
        return httpx.get(f"{settings.supabase_url}/auth/v1/user", headers={
            "apikey": settings.supabase_publishable_key, "Authorization": f"Bearer {token}"
        }, timeout=10.0)
    except httpx.RequestError as exc:
        raise HTTPException(503, "Authentication service is unavailable.") from exc


def parse_identity(response: httpx.Response, token: str) -> AuthenticatedUser:
    if response.status_code in (401, 403):
        raise HTTPException(401, "The access token is invalid or expired.",
                            headers={"WWW-Authenticate": "Bearer"})
    if response.is_error:
        raise HTTPException(503, "Authentication service could not verify the access token.")
    try:
        payload = response.json()
        if not isinstance(payload, dict) or not isinstance(payload.get("id"), str):
            raise ValueError("Missing authenticated user ID.")
        email = payload.get("email")
        if email is not None and not isinstance(email, str):
            raise ValueError("Invalid authenticated email.")
        return AuthenticatedUser(payload["id"], token, email)
    except (ValueError, TypeError) as exc:
        raise HTTPException(503, "Authentication service returned an invalid response.") from exc


def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
    settings: Annotated[AppSettings, Depends(get_app_settings)],
) -> AuthenticatedUser:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(401, "Authentication is required.", headers={"WWW-Authenticate": "Bearer"})
    return parse_identity(verify_token(credentials.credentials, settings), credentials.credentials)
