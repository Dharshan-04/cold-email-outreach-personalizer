from backend.app.api.v1.endpoints.settings import brand_from_row


def test_brand_settings_ignore_database_metadata():
    brand = brand_from_row({"user_id": "user", "company_name": "Acme", "id": "row"})
    assert brand.company_name == "Acme"
    assert brand.brand_voice == ""
