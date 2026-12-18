"""CSV upload processing with per-record failure isolation."""

from __future__ import annotations

from io import BytesIO
from typing import Callable

import pandas as pd

REQUIRED_COLUMNS = {"name", "company", "role"}
OPTIONAL_COLUMNS = {
    "email",
    "industry",
    "location",
    "personal_note",
    "profile",
}


def read_prospect_csv(content: bytes) -> pd.DataFrame:
    """Read a CSV and validate required columns."""

    try:
        frame = pd.read_csv(BytesIO(content))
    except (pd.errors.EmptyDataError, pd.errors.ParserError, UnicodeDecodeError) as exc:
        raise ValueError("The uploaded file is not a valid CSV.") from exc

    normalized = {
        str(column): str(column).strip().lower()
        for column in frame.columns
    }
    frame = frame.rename(columns=normalized)
    missing = REQUIRED_COLUMNS - set(normalized.values())
    if missing:
        raise ValueError(
            "Missing required CSV columns: " + ", ".join(sorted(missing))
        )
    if frame.empty:
        raise ValueError("The CSV contains no prospect records.")
    return frame


def process_prospect_rows(
    frame: pd.DataFrame,
    processor: Callable[[dict[str, object]], dict[str, object]],
) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
    """Process records independently and retain successes plus failures."""

    successes: list[dict[str, object]] = []
    failures: list[dict[str, object]] = []

    for row_number, (_, row) in enumerate(frame.iterrows(), start=2):
        raw = row.where(pd.notna(row), "").to_dict()
        try:
            result = processor(raw)
            successes.append({"row": row_number, **result})
        except Exception as exc:
            failures.append(
                {
                    "row": row_number,
                    "error": str(exc),
                    "prospect": str(raw.get("name", "")).strip(),
                }
            )
    return successes, failures
