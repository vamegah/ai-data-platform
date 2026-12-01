from typing import Annotated, Literal

from fastapi import Depends, FastAPI
from pydantic import BaseModel

from universal_ai_data_transformer.api.security import (
    AuthenticatedPrincipal,
    require_scopes,
)


class LivenessResponse(BaseModel):
    status: Literal["ok"]


class CurrentUserResponse(BaseModel):
    subject: str
    tenant_id: str


app = FastAPI(
    title="Universal AI Data Transformation API",
    version="0.1.0",
)


@app.get("/health/live", response_model=LivenessResponse, tags=["operations"])
def liveness() -> LivenessResponse:
    """Report that the API process is responsive without exposing dependency state."""
    return LivenessResponse(status="ok")


@app.get("/v1/me", response_model=CurrentUserResponse, tags=["identity"])
def current_user(
    principal: Annotated[
        AuthenticatedPrincipal,
        Depends(require_scopes("platform.read")),
    ],
) -> CurrentUserResponse:
    """Return the authenticated subject and tenant from a validated access token."""
    return CurrentUserResponse(
        subject=principal.subject,
        tenant_id=principal.tenant_id,
    )
