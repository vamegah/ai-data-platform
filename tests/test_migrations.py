from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect


def test_initial_migration_creates_sources_table() -> None:
    engine = create_engine("sqlite://")
    connection = engine.connect()
    config = Config(str(Path(__file__).parents[1] / "alembic.ini"))
    config.attributes["connection"] = connection

    try:
        command.upgrade(config, "head")
        inspector = inspect(connection)
        assert {"sources", "alembic_version"}.issubset(set(inspector.get_table_names()))
        assert "tenant_id" in {
            column["name"] for column in inspector.get_columns("sources")
        }
        assert "ix_sources_tenant_created" in {
            index["name"] for index in inspector.get_indexes("sources")
        }
    finally:
        connection.close()
        engine.dispose()
