"""Validation helpers for profiles and uploaded data."""

from __future__ import annotations

from io import BytesIO

from pydantic import BaseModel, Field


class OutreachRequest(BaseModel):
    """Validated user selections for one outreach generation."""

    tone: str = Field(min_length=2, max_length=50)
    goal: str = Field(min_length=2, max_length=100)
    profile_text: str = Field(min_length=2)


def validate_profile_text(profile_text: str) -> str:
    """Validate free-text prospect information."""

    text = profile_text.strip()
    if not text:
        raise ValueError("Enter a prospect profile before generating.")
    if len(text) < 10:
        raise ValueError("Add enough prospect information for a useful email.")
    return text


def validate_csv_upload(filename: str, content: bytes) -> None:
    """Perform basic upload checks before Pandas reads the file."""

    if not filename.lower().endswith(".csv"):
        raise ValueError("Only CSV files are supported.")
    if not content:
        raise ValueError("The uploaded CSV file is empty.")
    if len(content) > 10 * 1024 * 1024:
        raise ValueError("CSV files must be smaller than 10 MB.")
