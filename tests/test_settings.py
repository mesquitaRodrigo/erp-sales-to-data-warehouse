"""Tests for the credential rules in config/settings.py.

There must be no default password: importing the settings module
without DB_USER/DB_PASSWORD (and without DATABASE_URL) fails with
a clear error, and DATABASE_URL alone is accepted.
"""

import importlib
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture()
def settings_module(monkeypatch):
    """Import config.settings once with a valid environment.

    The module raises at import time when neither DATABASE_URL nor
    DB_USER/DB_PASSWORD is set, so the fixture starts from a valid
    DATABASE_URL; each test then reloads it with its own env.
    """
    for var in ("DB_USER", "DB_PASSWORD", "DB_HOST", "DB_PORT", "DB_NAME"):
        monkeypatch.delenv(var, raising=False)
    monkeypatch.setenv("DATABASE_URL", "postgresql://user:pass@localhost:5432/portfolio_db")
    sys.modules.pop("config.settings", None)
    sys.modules.pop("config", None)
    module = importlib.import_module("config.settings")
    yield module
    # Leave the module in a usable state for any later import.
    sys.modules.pop("config.settings", None)
    sys.modules.pop("config", None)


def test_requires_db_user_and_password(settings_module, monkeypatch):
    monkeypatch.delenv("DB_USER", raising=False)
    monkeypatch.delenv("DB_PASSWORD", raising=False)
    monkeypatch.delenv("DATABASE_URL", raising=False)
    with pytest.raises(RuntimeError, match="DB_USER"):
        importlib.reload(settings_module)


def test_accepts_database_url_without_user_password(settings_module, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "postgresql://user:pass@localhost:5432/portfolio_db")
    monkeypatch.delenv("DB_USER", raising=False)
    monkeypatch.delenv("DB_PASSWORD", raising=False)
    reloaded = importlib.reload(settings_module)
    assert reloaded.DATABASE_URL == "postgresql://user:pass@localhost:5432/portfolio_db"


def test_builds_url_from_user_and_password(settings_module, monkeypatch):
    monkeypatch.setenv("DB_USER", "test_user")
    monkeypatch.setenv("DB_PASSWORD", "test_password")
    monkeypatch.delenv("DATABASE_URL", raising=False)
    reloaded = importlib.reload(settings_module)
    assert reloaded.DB_CONFIG["user"] == "test_user"
    assert reloaded.DB_CONFIG["password"] == "test_password"
    assert "localhost:5434/portfolio_db" in reloaded.DATABASE_URL


def test_env_example_has_placeholders_not_real_passwords():
    example = (REPO_ROOT / ".env.example").read_text()
    assert "DB_USER=" in example
    assert "DB_PASSWORD=" in example
    assert "choose-a-strong-password" in example


def test_gitignore_ignores_generated_parquet():
    gitignore = (REPO_ROOT / ".gitignore").read_text()
    assert "data/raw/*.parquet" in gitignore
    assert "data/curated/*.parquet" in gitignore
    assert "data/analytics/*.parquet" in gitignore
