"""Prospect profile parsing and normalization."""

from __future__ import annotations

from typing import Any, Mapping

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ProspectProfile(BaseModel):
    """Structured prospect information."""

    model_config = ConfigDict(extra="ignore")

    name: str = ""
    company: str = ""
    role: str = ""
    email: str = ""
    industry: str = ""
    location: str = ""
    personal_note: str = ""
    profile_text: str = ""

    @field_validator("*", mode="before")
    @classmethod
    def clean_text(cls, value: Any) -> str:
        if value is None:
            return ""
        return str(value).strip()

    def missing_fields(self) -> list[str]:
        """Return fields that are empty."""

        return [
            field
            for field in ("name", "company", "role")
            if not getattr(self, field).strip()
        ]

    def display_text(self) -> str:
        """Create a readable profile block for prompts."""

        parts = []
        if self.name:
            parts.append(f"Name: {self.name}")
        if self.role:
            parts.append(f"Role: {self.role}")
        if self.company:
            parts.append(f"Company: {self.company}")
        if self.industry:
            parts.append(f"Industry: {self.industry}")
        if self.location:
            parts.append(f"Location: {self.location}")
        if self.email:
            parts.append(f"Email: {self.email}")
        if self.personal_note:
            parts.append(f"Relevant context: {self.personal_note}")
        if self.profile_text:
            parts.append(f"Additional profile: {self.profile_text}")
        return "\n".join(parts)


def parse_profile(profile: Mapping[str, Any] | str) -> ProspectProfile:
    """Convert raw mapping or free-text input into a prospect profile."""

    if isinstance(profile, str):
        text = profile.strip()
        if not text:
            raise ValueError("Prospect profile cannot be empty.")
        return ProspectProfile(profile_text=text)
    if not isinstance(profile, Mapping):
        raise ValueError("Prospect profile must be text or a mapping.")

    normalized = {str(key).strip().lower(): value for key, value in profile.items()}
    aliases = {
        "personal_note": normalized.get("personal_note")
        or normalized.get("personal context")
        or normalized.get("notes"),
        "profile_text": normalized.get("profile_text")
        or normalized.get("profile")
        or "",
    }
    data = dict(normalized)
    data.update(aliases)
    parsed = ProspectProfile.model_validate(data)
    if not parsed.display_text():
        raise ValueError("Prospect profile cannot be empty.")
    return parsed
