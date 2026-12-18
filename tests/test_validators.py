"""Tests for input and file validation."""
import pytest

from utils.validators import validate_csv_upload, validate_profile_text


def test_validate_profile_text_rejects_empty_profile():
    with pytest.raises(ValueError, match="Enter a prospect"):
        validate_profile_text(" ")


def test_validate_csv_upload_rejects_wrong_extension():
    with pytest.raises(ValueError, match="Only CSV"):
        validate_csv_upload("prospects.xlsx", b"data")
