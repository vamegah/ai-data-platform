import os
from collections.abc import Callable
from dataclasses import dataclass
from functools import lru_cache
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import PyJWKClient, PyJWKClientConnectionError, PyJWKClientError
from pydantic import BaseModel, Field


@dataclass(frozen=True)
class OIDCSettings:
    issuer: str | None
    audience: str | None
    jwks_url: str | None
    tenant_claim_name: str

    @classmethod
    def from_environment(cls) -> "OIDCSettings":
        return cls(
            issuer=os.getenv("OIDC_ISSUER"),
            audience=os.getenv("OIDC_AUDIENCE"),
            jwks_url=os.getenv("OIDC_JWKS_URL"),
            tenant_claim_name=os.getenv("OIDC_TENANT_CLAIM", "tenant_id"),
        )

class AuthenticatedPrincipal(BaseModel):
    subject: str = Field(min_length=1, max_length=255)
    tenant_id: str = Field(min_length=1, max_length=128)
    scopes: tuple[str, ...] = ()


bearer_scheme = HTTPBearer(auto_error=False)


def get_oidc_settings() -> OIDCSettings:
    return OIDCSettings.from_environment()


@lru_cache(maxsize=8)
def _jwks_client(jwks_url: str) -> PyJWKClient:
    return PyJWKClient(jwks_url)


def get_current_principal(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(bearer_scheme),
    ],
    settings: Annotated[OIDCSettings, Depends(get_oidc_settings)],
) -> AuthenticatedPrincipal:
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Bearer access token required",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if (
        not isinstance(settings.issuer, str)
        or not settings.issuer.strip()
        or not isinstance(settings.audience, str)
        or not settings.audience.strip()
        or not isinstance(settings.jwks_url, str)
        or not settings.jwks_url.strip()
        or not settings.tenant_claim_name.strip()
    ):
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="OIDC authentication is not configured",
        )

    try:
        signing_key = _jwks_client(settings.jwks_url).get_signing_key_from_jwt(
            credentials.credentials
        )
    except PyJWKClientConnectionError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Identity provider signing keys are unavailable",
        ) from exc
    except PyJWKClientError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid bearer access token",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc

    try:
        claims = jwt.decode(
            credentials.credentials,
            signing_key.key,
            algorithms=["RS256"],
            audience=settings.audience,
            issuer=settings.issuer,
            options={
                "require": [
                    "exp",
                    "iat",
                    "iss",
                    "aud",
                    "sub",
                    settings.tenant_claim_name,
                ]
            },
        )
    except jwt.InvalidTokenError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid bearer access token",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc

    subject = claims.get("sub")
    tenant_id = claims.get(settings.tenant_claim_name)
    scope_claim = claims.get("scope", "")
    if (
        not isinstance(subject, str)
        or not subject.strip()
        or len(subject) > 255
        or not isinstance(tenant_id, str)
        or not tenant_id.strip()
        or len(tenant_id) > 128
        or not isinstance(scope_claim, str)
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid bearer access token claims",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return AuthenticatedPrincipal(
        subject=subject,
        tenant_id=tenant_id,
        scopes=tuple(scope_claim.split()),
    )


def require_scopes(*required_scopes: str) -> Callable[..., AuthenticatedPrincipal]:
    def dependency(
        principal: Annotated[AuthenticatedPrincipal, Depends(get_current_principal)],
    ) -> AuthenticatedPrincipal:
        if not set(required_scopes).issubset(principal.scopes):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions",
            )
        return principal

    return dependency
