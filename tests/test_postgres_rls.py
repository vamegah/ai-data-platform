import os
from pathlib import Path
from uuid import uuid4

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, select, text
from sqlalchemy.exc import DBAPIError
from sqlalchemy.orm import Session

from universal_ai_data_transformer.db.models import SourceRecord
from universal_ai_data_transformer.db.session import (
    normalize_database_url,
    set_tenant_database_context,
)


def test_postgres_rls_isolates_source_reads_and_writes() -> None:
    database_url = os.getenv("TEST_POSTGRES_URL")
    if not database_url:
        pytest.skip("Set TEST_POSTGRES_URL to run PostgreSQL RLS integration tests")

    engine = create_engine(normalize_database_url(database_url))
    try:
        with engine.connect() as connection:
            transaction = connection.begin()
            try:
                role = connection.execute(
                    text(
                        "SELECT rolsuper, rolbypassrls FROM pg_roles "
                        "WHERE rolname = current_user"
                    )
                ).one()
                assert not role.rolsuper and not role.rolbypassrls, (
                    "TEST_POSTGRES_URL must use a role without SUPERUSER or BYPASSRLS"
                )

                schema_name = f"test_rls_{uuid4().hex}"
                quoted_schema = connection.dialect.identifier_preparer.quote(schema_name)
                connection.exec_driver_sql(f"CREATE SCHEMA {quoted_schema}")
                connection.exec_driver_sql(f"SET LOCAL search_path TO {quoted_schema}")

                config = Config(str(Path(__file__).parents[1] / "alembic.ini"))
                config.attributes["connection"] = connection
                command.upgrade(config, "head")

                tenant_a_source = SourceRecord(
                    id=uuid4(),
                    tenant_id="tenant-a",
                    source_type="upload",
                    configuration={"filename": "tenant-a.csv"},
                    configuration_version="1",
                    status="registered",
                )
                tenant_b_source = SourceRecord(
                    id=uuid4(),
                    tenant_id="tenant-b",
                    source_type="upload",
                    configuration={"filename": "tenant-b.csv"},
                    configuration_version="1",
                    status="registered",
                )

                with Session(bind=connection) as session:
                    set_tenant_database_context(session, "tenant-a")
                    session.add(tenant_a_source)
                    session.flush()

                    set_tenant_database_context(session, "tenant-b")
                    session.expire_all()
                    assert session.scalars(select(SourceRecord)).all() == []

                    session.add(tenant_b_source)
                    session.flush()

                    set_tenant_database_context(session, "tenant-a")
                    session.expire_all()
                    assert session.scalars(select(SourceRecord)).all() == [tenant_a_source]

                    with pytest.raises(DBAPIError):
                        with session.begin_nested():
                            session.add(
                                SourceRecord(
                                    id=uuid4(),
                                    tenant_id="tenant-b",
                                    source_type="upload",
                                    configuration={"filename": "cross-tenant.csv"},
                                    configuration_version="1",
                                    status="registered",
                                )
                            )
                            session.flush()
            finally:
                if transaction.is_active:
                    transaction.rollback()
    finally:
        engine.dispose()
