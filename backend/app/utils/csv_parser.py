from __future__ import annotations

from io import BytesIO

import pandas as pd

from modules.csv_processor import read_prospect_csv
from utils.validators import validate_csv_upload

MAX_BATCH_ROWS = 50
MAX_BATCH_BYTES = 1_000_000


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
