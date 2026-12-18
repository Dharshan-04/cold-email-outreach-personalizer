from backend.app.utils.exporter import failed_rows_to_csv


def test_failed_export_excludes_successes_and_escapes_formulas():
    result = failed_rows_to_csv([
        {"row_number": 2, "status": "succeeded"},
        {"row_number": 3, "status": "failed", "error_code": "=unsafe"},
    ])
    assert "3,'=unsafe" in result
    assert "2," not in result
