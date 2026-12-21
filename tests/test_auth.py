"""Security regression tests for JWT configuration and validation."""

import importlib

import pytest


def _load_auth(monkeypatch, secret: str):
    monkeypatch.setenv("JWT_SECRET_KEY", secret)
    import middleware.auth as auth

    return importlib.reload(auth)


def test_missing_secret_fails_fast(monkeypatch):
    monkeypatch.delenv("JWT_SECRET_KEY", raising=False)

    with pytest.raises(RuntimeError, match="JWT_SECRET_KEY"):
        import middleware.auth as auth

        importlib.reload(auth)
        auth.get_auth_manager()


def test_short_secret_fails_fast(monkeypatch):
    with pytest.raises(RuntimeError, match="32 characters"):
        auth = _load_auth(monkeypatch, "too-short")
        auth.get_auth_manager()


def test_token_round_trip_uses_configured_secret(monkeypatch):
    auth = _load_auth(monkeypatch, "a" * 48)

    token = auth.get_auth_manager().create_access_token("user-123")

    assert auth.get_auth_manager().verify_token(token)["user_id"] == "user-123"
