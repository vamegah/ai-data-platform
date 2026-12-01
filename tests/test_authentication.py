import asyncio
import json
from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

import httpx
import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives.asymmetric.rsa import RSAPrivateKey, RSAPublicKey
from fastapi.exceptions import RequestValidationError
from starlette.requests import Request

from universal_ai_data_transformer.api.app import app, handle_validation_exception
from universal_ai_data_transformer.api.security import (
    OIDCSettings,
    _jwks_client,
    get_oidc_settings,
)


@pytest.fixture
def signing_keys() -> tuple[RSAPrivateKey, RSAPublicKey]:
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    return private_key, private_key.public_key()


@pytest.fixture
def oidc_settings() -> OIDCSettings:
    return OIDCSettings(
        issuer="https://identity.example.test/",
        audience="platform-api",
        jwks_url="https://identity.example.test/.well-known/jwks.json",
        tenant_claim_name="tenant_id",
    )


def make_token(private_key: RSAPrivateKey, **overrides: object) -> str:
    now = datetime.now(UTC)
    claims: dict[str, object] = {
        "iss": "https://identity.example.test/",
        "aud": "platform-api",
        "sub": "user-123",
        "tenant_id": "tenant-456",
        "scope": "platform.read",
        "iat": now,
        "exp": now + timedelta(minutes=5),
    }
    claims.update(overrides)
    return jwt.encode(claims, private_key, algorithm="RS256")


def get_response(path: str, token: str | None = None) -> httpx.Response:
    async def request() -> httpx.Response:
        transport = httpx.ASGITransport(app=app)
        headers = {"Authorization": f"Bearer {token}"} if token else {}
        async with httpx.AsyncClient(
            transport=transport,
            base_url="http://test",
            headers=headers,
        ) as client:
            return await client.get(path)

    return asyncio.run(request())


def configure_auth(
    monkeypatch: pytest.MonkeyPatch,
    settings: OIDCSettings,
    public_key: RSAPublicKey,
) -> None:
    class TestJwksClient:
        def get_signing_key_from_jwt(self, token: str) -> SimpleNamespace:
            assert jwt.get_unverified_header(token)["alg"] == "RS256"
            return SimpleNamespace(key=public_key)

    def fake_jwks_client(jwks_url: str) -> TestJwksClient:
        assert jwks_url == settings.jwks_url
        return TestJwksClient()

    app.dependency_overrides[get_oidc_settings] = lambda: settings
    monkeypatch.setattr(
        "universal_ai_data_transformer.api.security._jwks_client",
        fake_jwks_client,
    )


@pytest.fixture(autouse=True)
def clear_dependency_overrides() -> Iterator[None]:
    app.dependency_overrides.clear()
    _jwks_client.cache_clear()
    yield
    app.dependency_overrides.clear()
    _jwks_client.cache_clear()


def test_current_user_returns_validated_tenant(
    monkeypatch: pytest.MonkeyPatch,
    oidc_settings: OIDCSettings,
    signing_keys: tuple[RSAPrivateKey, RSAPublicKey],
) -> None:
    private_key, public_key = signing_keys
    configure_auth(monkeypatch, oidc_settings, public_key)

    response = get_response("/v1/me", make_token(private_key))

    assert response.status_code == 200
    assert response.json() == {"subject": "user-123", "tenant_id": "tenant-456"}


def test_current_user_rejects_missing_bearer_token() -> None:
    response = get_response("/v1/me")

    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"
    assert response.headers["content-type"] == "application/problem+json"
    body = response.json()
    assert body["status"] == 401
    assert body["request_id"] == response.headers["x-request-id"]
    assert body["instance"] == "/v1/me"


def test_validation_error_uses_problem_details_without_echoing_input() -> None:
    request = Request(
        {
            "type": "http",
            "asgi": {"version": "3.0"},
            "http_version": "1.1",
            "method": "POST",
            "scheme": "https",
            "path": "/v1/sources",
            "raw_path": b"/v1/sources",
            "query_string": b"",
            "root_path": "",
            "headers": [],
            "client": ("test", 1234),
            "server": ("test", 443),
        }
    )
    request.state.request_id = "request-123"
    error = RequestValidationError(
        [
            {
                "type": "missing",
                "loc": ("body", "type"),
                "msg": "Field required",
                "input": "sensitive-value",
            }
        ]
    )

    response = asyncio.run(handle_validation_exception(request, error))
    body = json.loads(response.body)

    assert response.status_code == 422
    assert response.media_type == "application/problem+json"
    assert body["type"] == "about:blank"
    assert body["request_id"] == "request-123"
    assert body["errors"] == [{"location": ["body", "type"], "code": "missing"}]
    assert "sensitive-value" not in response.body.decode()


def test_current_user_rejects_wrong_audience(
    monkeypatch: pytest.MonkeyPatch,
    oidc_settings: OIDCSettings,
    signing_keys: tuple[RSAPrivateKey, RSAPublicKey],
) -> None:
    private_key, public_key = signing_keys
    configure_auth(monkeypatch, oidc_settings, public_key)

    response = get_response(
        "/v1/me",
        make_token(private_key, aud="another-api"),
    )

    assert response.status_code == 401


def test_current_user_rejects_missing_tenant_claim(
    monkeypatch: pytest.MonkeyPatch,
    oidc_settings: OIDCSettings,
    signing_keys: tuple[RSAPrivateKey, RSAPublicKey],
) -> None:
    private_key, public_key = signing_keys
    configure_auth(monkeypatch, oidc_settings, public_key)

    response = get_response(
        "/v1/me",
        make_token(private_key, tenant_id=None),
    )

    assert response.status_code == 401


def test_current_user_rejects_invalid_signature(
    monkeypatch: pytest.MonkeyPatch,
    oidc_settings: OIDCSettings,
    signing_keys: tuple[RSAPrivateKey, RSAPublicKey],
) -> None:
    _, public_key = signing_keys
    other_private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    configure_auth(monkeypatch, oidc_settings, public_key)

    response = get_response(
        "/v1/me",
        make_token(other_private_key),
    )

    assert response.status_code == 401


def test_current_user_fails_closed_when_oidc_is_unconfigured(
    signing_keys: tuple[RSAPrivateKey, RSAPublicKey],
) -> None:
    private_key, _ = signing_keys
    app.dependency_overrides[get_oidc_settings] = lambda: OIDCSettings(
        issuer=None,
        audience=None,
        jwks_url=None,
        tenant_claim_name="tenant_id",
    )

    response = get_response(
        "/v1/me",
        make_token(private_key),
    )

    assert response.status_code == 503


def test_current_user_requires_read_scope(
    monkeypatch: pytest.MonkeyPatch,
    oidc_settings: OIDCSettings,
    signing_keys: tuple[RSAPrivateKey, RSAPublicKey],
) -> None:
    private_key, public_key = signing_keys
    configure_auth(monkeypatch, oidc_settings, public_key)

    response = get_response(
        "/v1/me",
        make_token(private_key, scope="platform.write"),
    )

    assert response.status_code == 403
