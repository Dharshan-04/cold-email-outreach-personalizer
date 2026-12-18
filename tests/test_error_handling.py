"""Tests for application error handling."""
"""Tests for application error handling."""

from modules.profile_parser import parse_profile


def test_parse_profile_rejects_empty_profile():
    try:
        parse_profile("")
    except ValueError as error:
        assert "cannot be empty" in str(error)
    else:
        raise AssertionError("Empty profiles must be rejected.")
