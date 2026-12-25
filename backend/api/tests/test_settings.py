"""Settings tests."""

from backend.api.app.core.config import Settings


def test_settings_defaults_and_cors() -> None:
    settings = Settings(
        cors_origins="http://localhost:3000, http://127.0.0.1:3000",
        database_url="postgresql+psycopg://user:pass@localhost:5432/test",
    )
    assert settings.app_name == "WiseFlow"
    assert settings.cors_origin_list == [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]
