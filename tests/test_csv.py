"""Tests for CSV prospect processing."""
"""Tests for CSV prospect processing."""

import pytest

from modules.csv_processor import process_prospect_rows, read_prospect_csv


def test_read_prospect_csv_requires_columns():
    content = b"name,company\nJordan,Northstar"

    with pytest.raises(ValueError, match="Missing required CSV columns"):
        read_prospect_csv(content)


def test_process_rows_preserves_successes_and_failures():
    import pandas as pd

    frame = pd.DataFrame(
        [
            {"name": "Jordan", "company": "Northstar", "role": "VP"},
            {"name": "Sam", "company": "", "role": "Director"},
        ]
    )

    def process(raw):
        if not raw["company"]:
            raise ValueError("Missing company")
        return {"name": raw["name"], "subject": "Hello"}

    successes, failures = process_prospect_rows(frame, process)

    assert len(successes) == 1
    assert len(failures) == 1
    assert failures[0]["row"] == 3
