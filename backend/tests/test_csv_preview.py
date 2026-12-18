import pytest

from backend.app.utils.csv_parser import preview_batch_csv, prospect_key


def test_preview_preserves_custom_headers_and_quoted_values():
    result = preview_batch_csv("prospects.csv", b'Full Name,Employer\n"Lee, Jo",Acme\n')
    assert result["columns"] == ["Full Name", "Employer"]
    assert result["rows"] == [{"Full Name": "Lee, Jo", "Employer": "Acme"}]


def test_preview_rejects_duplicate_headers_and_mismatched_rows():
    for content in (b"a,a\nx,y", b"a,b\nx,y,z"):
        with pytest.raises(ValueError):
            preview_batch_csv("prospects.csv", content)


def test_prospect_key_normalizes_email_and_profile():
    assert prospect_key({"email": " A@Example.com "}) == prospect_key({"email": "a@example.com"})
    assert prospect_key({"name": " Lee ", "company": "ACME"}) == prospect_key({"name": "lee", "company": "acme"})
