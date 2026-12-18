from __future__ import annotations

from io import BytesIO
import csv
from io import StringIO

import pandas as pd

from modules.csv_processor import read_prospect_csv
from utils.validators import validate_csv_upload

MAX_BATCH_ROWS = 50
MAX_BATCH_BYTES = 1_000_000


def preview_batch_csv(filename: str, content: bytes) -> dict[str, object]:
    """Read bounded CSV data for column mapping before generation."""
    if not filename.lower().endswith(".csv") or len(content) > MAX_BATCH_BYTES:
        raise ValueError("Upload a CSV file smaller than 1 MB.")
    try:
        reader = csv.DictReader(StringIO(content.decode("utf-8-sig")), strict=True)
        columns = reader.fieldnames or []
        if not columns or len(set(columns)) != len(columns):
            raise ValueError("CSV must have unique column names.")
        rows = []
        for row in reader:
            if None in row or any(value is None for value in row.values()):
                raise ValueError("CSV rows must match the header columns.")
            rows.append(row)
            if len(rows) > MAX_BATCH_ROWS:
                raise ValueError(f"CSV uploads are limited to {MAX_BATCH_ROWS} rows.")
        if not rows:
            raise ValueError("The CSV contains no prospect records.")
        return {"columns": columns, "rows": rows}
    except (UnicodeDecodeError, csv.Error) as exc:
        raise ValueError("The uploaded file is not a valid UTF-8 CSV.") from exc


def parse_batch_csv(filename: str, content: bytes) -> pd.DataFrame:
    if len(content) > MAX_BATCH_BYTES:
        raise ValueError("CSV uploads are limited to 1 MB.")
    validate_csv_upload(filename, content)
    frame = read_prospect_csv(content)
    if len(frame) > MAX_BATCH_ROWS:
        raise ValueError(f"CSV uploads are limited to {MAX_BATCH_ROWS} rows.")
    return frame


def row_to_profile(row: pd.Series) -> dict[str, str]:
    cleaned = row.where(pd.notna(row), "")
    return {str(key): str(value).strip() for key, value in cleaned.items()}


def prospect_key(data: dict[str, str]) -> tuple[str, ...]:
    """Identify repeated prospects within one upload."""
    email = data.get("email", "").strip().casefold()
    if email:
        return ("email", email)
    return ("profile", *(data.get(field, "").strip().casefold() for field in ("name", "company", "role")))
