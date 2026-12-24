"""Tests for environment-backed settings."""

import pytest

from backend.api.app.config.settings import Settings


def test_settings_loads_database_url_from_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_URL", "postgresql://test:test@localhost/test")

    settings = Settings(_env_file=None)

    assert settings.database_url == "postgresql://test:test@localhost/test"
