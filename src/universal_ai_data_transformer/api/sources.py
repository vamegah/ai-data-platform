from datetime import datetime
from enum import StrEnum
from typing import Annotated, Literal
from urllib.parse import urlsplit
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, ConfigDict, Field, field_validator
from sqlalchemy import select
from sqlalchemy.orm import Session

from universal_ai_data_transformer.api.security import (
    AuthenticatedPrincipal,
    require_scopes,
)
from universal_ai_data_transformer.db.models import SourceRecord
from universal_ai_data_transformer.db.session import (
    get_session,
    set_tenant_database_context,
)

router = APIRouter(prefix="/v1/sources", tags=["sources"])


class SourceType(StrEnum):
    UPLOAD = "upload"
    POSTGRES = "postgres"
    S3 = "s3"


class UploadConfiguration(BaseModel):
    model_config = ConfigDict(extra="forbid")

    filename: str = Field(min_length=1, max_length=255, pattern=r"^[^/\\\x00-\x1f]+$")


class PostgreSQLConfiguration(BaseModel):
    model_config = ConfigDict(extra="forbid")

    credential_ref: str = Field(
        min_length=10,
        max_length=255,
        pattern=r"^secret://[A-Za-z0-9][A-Za-z0-9._/-]{0,247}$",
    )
    host: str = Field(
        min_length=1,
        max_length=253,
        pattern=r"^[A-Za-z0-9._:-]+$",
    )
    port: int = Field(default=5432, ge=1, le=65535)
    database: str = Field(
        min_length=1,
        max_length=63,
        pattern=r"^[A-Za-z_][A-Za-z0-9_$]{0,62}$",
    )
    schema_name: str | None = Field(
        default=None,
        alias="schema",
        max_length=63,
        pattern=r"^[A-Za-z_][A-Za-z0-9_$]{0,62}$",
    )
    tables: list[Annotated[str, Field(pattern=r"^[A-Za-z_][A-Za-z0-9_$]{0,62}$")]] = Field(
        min_length=1,
        max_length=100,
    )


class S3Configuration(BaseModel):
    model_config = ConfigDict(extra="forbid")

    credential_ref: str = Field(
        min_length=10,
        max_length=255,
        pattern=r"^secret://[A-Za-z0-9][A-Za-z0-9._/-]{0,247}$",
    )
    bucket: str = Field(
        min_length=3,
        max_length=63,
        pattern=r"^[a-z0-9][a-z0-9.-]{1,61}[a-z0-9]$",
    )
    prefix: str = Field(default="", max_length=1024, pattern=r"^[^\x00-\x1f]*$")
    endpoint_url: str | None = Field(default=None, max_length=2048)

    @field_validator("endpoint_url")
    @classmethod
    def reject_endpoint_credentials(cls, value: str | None) -> str | None:
        if value is None:
            return None

        parsed = urlsplit(value)
        if (
            parsed.scheme not in {"http", "https"}
            or not parsed.hostname
            or parsed.username is not None
            or parsed.password is not None
            or parsed.query
            or parsed.fragment
        ):
            raise ValueError("Endpoint URL must not contain credentials or query parameters")
        return value


class UploadSourceRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    type: Literal["upload"]
    configuration: UploadConfiguration


class PostgreSQLSourceRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    type: Literal["postgres"]
    configuration: PostgreSQLConfiguration


class S3SourceRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    type: Literal["s3"]
    configuration: S3Configuration


SourceCreateRequest = Annotated[
    UploadSourceRequest | PostgreSQLSourceRequest | S3SourceRequest,
    Field(discriminator="type"),
]


class SourceResponse(BaseModel):
    id: UUID
    type: SourceType
    configuration_version: str
    status: Literal["registered"]
    created_at: datetime


class SourceListResponse(BaseModel):
    items: list[SourceResponse]
    next_offset: int | None


def _response(source: SourceRecord) -> SourceResponse:
    return SourceResponse(
        id=source.id,
        type=SourceType(source.source_type),
        configuration_version=source.configuration_version,
        status="registered",
        created_at=source.created_at,
    )


@router.post("", response_model=SourceResponse, status_code=status.HTTP_201_CREATED)
def create_source(
    payload: SourceCreateRequest,
    principal: Annotated[
        AuthenticatedPrincipal,
        Depends(require_scopes("platform.write")),
    ],
    session: Annotated[Session, Depends(get_session)],
) -> SourceResponse:
    set_tenant_database_context(session, principal.tenant_id)
    source = SourceRecord(
        tenant_id=principal.tenant_id,
        source_type=payload.type,
        configuration=payload.configuration.model_dump(mode="json", by_alias=True),
        configuration_version="1",
        status="registered",
    )
    session.add(source)
    session.flush()
    session.refresh(source)
    response = _response(source)
    session.commit()
    return response


@router.get("", response_model=SourceListResponse)
def list_sources(
    principal: Annotated[
        AuthenticatedPrincipal,
        Depends(require_scopes("platform.read")),
    ],
    session: Annotated[Session, Depends(get_session)],
    limit: Annotated[int, Query(ge=1, le=100)] = 25,
    offset: Annotated[int, Query(ge=0, le=1_000_000)] = 0,
) -> SourceListResponse:
    set_tenant_database_context(session, principal.tenant_id)
    records = list(
        session.scalars(
            select(SourceRecord)
            .where(SourceRecord.tenant_id == principal.tenant_id)
            .order_by(SourceRecord.created_at.desc(), SourceRecord.id.desc())
            .offset(offset)
            .limit(limit + 1)
        )
    )
    has_more = len(records) > limit
    items = [_response(source) for source in records[:limit]]
    return SourceListResponse(
        items=items,
        next_offset=offset + limit if has_more else None,
    )


@router.get("/{source_id}", response_model=SourceResponse)
def get_source(
    source_id: UUID,
    principal: Annotated[
        AuthenticatedPrincipal,
        Depends(require_scopes("platform.read")),
    ],
    session: Annotated[Session, Depends(get_session)],
) -> SourceResponse:
    set_tenant_database_context(session, principal.tenant_id)
    source = session.scalar(
        select(SourceRecord).where(
            SourceRecord.id == source_id,
            SourceRecord.tenant_id == principal.tenant_id,
        )
    )
    if source is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Source not found",
        )
    return _response(source)
