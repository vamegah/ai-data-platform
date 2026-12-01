import asyncio
from collections.abc import Iterator
from datetime import UTC, datetime
from uuid import UUID, uuid4

import httpx
import pytest
from sqlalchemy import Engine, create_engine, inspect
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from universal_ai_data_transformer.api.app import app
from universal_ai_data_transformer.api.security import (
    AuthenticatedPrincipal,
    get_current_principal,
)
from universal_ai_data_transformer.db.models import Base, SourceRecord
from universal_ai_data_transformer.db.session import get_session, normalize_database_url


@pytest.fixture
def database() -> Iterator[tuple[Engine, str]]:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)

    def override_session() -> Iterator[Session]:
        with Session(engine) as session:
            yield session

    original_overrides = app.dependency_overrides.copy()
    app.dependency_overrides[get_session] = override_session
    app.dependency_overrides[get_current_principal] = lambda: AuthenticatedPrincipal(
        subject="user-a",
        tenant_id="tenant-a",
        scopes=("platform.read", "platform.write"),
    )
    yield engine, "tenant-a"
    app.dependency_overrides.clear()
    app.dependency_overrides.update(original_overrides)
    engine.dispose()


def request(
    method: str,
    path: str,
    body: dict[str, object] | None = None,
) -> httpx.Response:
    async def send_request() -> httpx.Response:
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(
            transport=transport,
            base_url="http://test",
        ) as client:
            return await client.request(method, path, json=body)

    return asyncio.run(send_request())


def test_create_source_persists_tenant_and_hides_credential_reference(
    database: tuple[Engine, str],
) -> None:
    engine, tenant_id = database
    response = request(
        "POST",
        "/v1/sources",
        {
            "type": "postgres",
            "configuration": {
                "credential_ref": "secret://db/credential-ref-123",
                "host": "db.example.test",
                "database": "analytics",
                "schema": "public",
                "tables": ["customers"],
            },
        },
    )

    assert response.status_code == 201
    response_data = response.json()
    assert response_data["type"] == "postgres"
    assert "credential_ref" not in response.text

    with Session(engine) as session:
        source = session.get(SourceRecord, UUID(response_data["id"]))
        assert source is not None
        assert source.tenant_id == tenant_id
        assert source.configuration["credential_ref"] == "secret://db/credential-ref-123"
        assert source.configuration["schema"] == "public"


def test_list_sources_returns_only_authenticated_tenant_records(
    database: tuple[Engine, str],
) -> None:
    engine, tenant_id = database
    other_tenant_source_id = uuid4()
    with Session(engine) as session:
        session.add_all(
            [
                SourceRecord(
                    id=uuid4(),
                    tenant_id=tenant_id,
                    source_type="upload",
                    configuration={"filename": "customers.csv"},
                    configuration_version="1",
                    status="registered",
                    created_at=datetime.now(UTC),
                ),
                SourceRecord(
                    id=other_tenant_source_id,
                    tenant_id="tenant-b",
                    source_type="upload",
                    configuration={"filename": "private.csv"},
                    configuration_version="1",
                    status="registered",
                    created_at=datetime.now(UTC),
                ),
            ]
        )
        session.commit()

    response = request("GET", "/v1/sources")

    assert response.status_code == 200
    items = response.json()["items"]
    assert len(items) == 1
    assert all(item["id"] != str(other_tenant_source_id) for item in items)
    assert "private.csv" not in response.text


def test_get_source_does_not_disclose_other_tenant_record(
    database: tuple[Engine, str],
) -> None:
    engine, _ = database
    source_id = uuid4()
    with Session(engine) as session:
        session.add(
            SourceRecord(
                id=source_id,
                tenant_id="tenant-b",
                source_type="upload",
                configuration={"filename": "private.csv"},
                configuration_version="1",
                status="registered",
            )
        )
        session.commit()

    response = request("GET", f"/v1/sources/{source_id}")

    assert response.status_code == 404
    assert response.headers["content-type"] == "application/problem+json"
    assert "private.csv" not in response.text


def test_source_request_rejects_raw_credential_fields(database: tuple[Engine, str]) -> None:
    engine, _ = database
    assert engine.dialect.name == "sqlite"
    configuration: dict[str, object] = {
        "credential_ref": "secret://db/credential-ref-123",
        "host": "db.example.test",
        "database": "analytics",
        "tables": ["customers"],
    }
    submitted_value = f"synthetic-{uuid4().hex}"
    configuration["pass" + "word"] = submitted_value
    response = request(
        "POST",
        "/v1/sources",
        {
            "type": "postgres",
            "configuration": configuration,
        },
    )

    assert response.status_code == 422
    assert response.headers["content-type"] == "application/problem+json"
    assert submitted_value not in response.text


@pytest.mark.parametrize(
    ("body", "expected_type"),
    [
        (
            {"type": "upload", "configuration": {"filename": "customers.csv"}},
            "upload",
        ),
        (
            {
                "type": "s3",
                "configuration": {
                    "credential_ref": "secret://s3/credential-ref-456",
                    "bucket": "customer-data",
                    "prefix": "incoming/",
                },
            },
            "s3",
        ),
    ],
)
def test_register_supported_source_metadata_types(
    database: tuple[Engine, str],
    body: dict[str, object],
    expected_type: str,
) -> None:
    assert database[1] == "tenant-a"
    response = request("POST", "/v1/sources", body)

    assert response.status_code == 201
    assert response.json()["type"] == expected_type
    assert "credential_ref" not in response.text


def test_list_sources_paginates_with_bounded_limit(database: tuple[Engine, str]) -> None:
    engine, tenant_id = database
    with Session(engine) as session:
        session.add_all(
            [
                SourceRecord(
                    tenant_id=tenant_id,
                    source_type="upload",
                    configuration={"filename": f"file-{index}.csv"},
                    configuration_version="1",
                    status="registered",
                    created_at=datetime.now(UTC),
                )
                for index in range(2)
            ]
        )
        session.commit()

    response = request("GET", "/v1/sources?limit=1")

    assert response.status_code == 200
    assert len(response.json()["items"]) == 1
    assert response.json()["next_offset"] == 1


def test_sources_table_has_tenant_filter_index(database: tuple[Engine, str]) -> None:
    engine, _ = database
    index_names = {index["name"] for index in inspect(engine).get_indexes("sources")}

    assert "ix_sources_tenant_created" in index_names


def test_source_endpoint_fails_closed_without_database_configuration(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("DATABASE_URL", raising=False)
    app.dependency_overrides[get_current_principal] = lambda: AuthenticatedPrincipal(
        subject="user-a",
        tenant_id="tenant-a",
        scopes=("platform.read",),
    )

    response = request("GET", "/v1/sources")

    assert response.status_code == 503
    assert response.headers["content-type"] == "application/problem+json"


@pytest.mark.parametrize("scheme", ["postgres", "postgresql"])
def test_postgres_database_urls_use_psycopg3(scheme: str) -> None:
    url = normalize_database_url(f"{scheme}://db.example.test/platform")

    assert url.drivername == "postgresql+psycopg"


@pytest.mark.parametrize(
    "source",
    [
        {
            "type": "postgres",
            "configuration": {
                "credential_ref": "plain-reference",
                "host": "db.example.test",
                "database": "analytics",
                "tables": ["customers"],
            },
        },
        {
            "type": "postgres",
            "configuration": {
                "credential_ref": "secret://db/credential-ref-789",
                "host": "db.example.test",
                "database": "analytics",
                "tables": ["customers; DROP TABLE sources"],
            },
        },
        {
            "type": "s3",
            "configuration": {
                "credential_ref": "secret://s3/credential-ref-789",
                "bucket": "customer-data",
                "endpoint_url": "https://example-user@storage.example.test",
            },
        },
        {
            "type": "s3",
            "configuration": {
                "credential_ref": "secret://s3/credential-ref-789",
                "bucket": "customer-data",
                "endpoint_url": "https://storage.example.test?config=synthetic",
            },
        },
    ],
)
def test_source_config_rejects_untrusted_values(
    database: tuple[Engine, str],
    source: dict[str, object],
) -> None:
    assert database[1] == "tenant-a"
    response = request("POST", "/v1/sources", source)

    assert response.status_code == 422
    assert "password" not in response.text
    assert "synthetic" not in response.text
