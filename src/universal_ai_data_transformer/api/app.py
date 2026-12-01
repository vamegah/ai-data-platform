from typing import Annotated, Literal
from uuid import uuid4

from fastapi import Depends, FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.middleware.base import RequestResponseEndpoint
from starlette.responses import Response

from universal_ai_data_transformer.api.security import (
    AuthenticatedPrincipal,
    require_scopes,
)
from universal_ai_data_transformer.api.sources import router as sources_router


class LivenessResponse(BaseModel):
    status: Literal["ok"]


class CurrentUserResponse(BaseModel):
    subject: str
    tenant_id: str


class ProblemResponse(BaseModel):
    type: str = "about:blank"
    title: str
    status: int
    detail: str | None = None
    instance: str
    request_id: str
    errors: list[dict[str, object]] | None = None


app = FastAPI(
    title="Universal AI Data Transformation API",
    version="0.1.0",
)
app.include_router(sources_router)


@app.middleware("http")
async def assign_request_id(
    request: Request,
    call_next: RequestResponseEndpoint,
) -> Response:
    request_id = str(uuid4())
    request.state.request_id = request_id
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    return response


@app.exception_handler(StarletteHTTPException)
async def handle_http_exception(
    request: Request,
    exc: StarletteHTTPException,
) -> JSONResponse:
    detail = exc.detail if isinstance(exc.detail, str) else None
    problem = ProblemResponse(
        title="Request failed",
        status=exc.status_code,
        detail=detail,
        instance=request.url.path,
        request_id=request.state.request_id,
    )
    return JSONResponse(
        status_code=exc.status_code,
        content=problem.model_dump(exclude_none=True),
        headers=exc.headers,
        media_type="application/problem+json",
    )


@app.exception_handler(RequestValidationError)
async def handle_validation_exception(
    request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    errors = [
        {
            "location": [str(part) for part in error["loc"]],
            "code": str(error["type"]),
        }
        for error in exc.errors()
    ]
    problem = ProblemResponse(
        title="Request validation failed",
        status=422,
        detail="One or more request fields are invalid.",
        instance=request.url.path,
        request_id=request.state.request_id,
        errors=errors,
    )
    return JSONResponse(
        status_code=422,
        content=problem.model_dump(exclude_none=True),
        media_type="application/problem+json",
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
