import csv
from io import StringIO
from typing import Any


def _safe_cell(value: Any) -> str:
    text = "" if value is None else str(value)
    if text.startswith(("=", "+", "-", "@", "\t", "\r")):
        return "'" + text
    return text


def emails_to_csv(rows: list[dict[str, Any]]) -> str:
    output = StringIO(newline="")
    columns = ("id", "subject", "body", "follow_up", "provider", "model")
    writer = csv.DictWriter(output, fieldnames=columns, extrasaction="ignore")
    writer.writeheader()
    for row in rows:
        writer.writerow({key: _safe_cell(row.get(key)) for key in columns})
    return output.getvalue()


def failed_rows_to_csv(rows: list[dict[str, Any]]) -> str:
    output = StringIO(newline="")
    columns = ("row_number", "error_code")
    writer = csv.DictWriter(output, fieldnames=columns, extrasaction="ignore")
    writer.writeheader()
    for row in rows:
        if row.get("status") == "failed":
            writer.writerow({key: _safe_cell(row.get(key)) for key in columns})
    return output.getvalue()
