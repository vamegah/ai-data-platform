import os
from logging.config import fileConfig

from alembic import context
from sqlalchemy import Connection, create_engine, pool

from universal_ai_data_transformer.db.models import Base
from universal_ai_data_transformer.db.session import normalize_database_url

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def run_migrations(connection: Connection) -> None:
    context.configure(
        connection=connection,
        target_metadata=target_metadata,
        compare_type=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_offline() -> None:
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise RuntimeError("DATABASE_URL must be configured for offline migrations")

    context.configure(
        url=database_url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connection = config.attributes.get("connection")
    if connection is not None:
        run_migrations(connection)
        return

    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise RuntimeError("DATABASE_URL must be configured to run migrations")

    engine = create_engine(normalize_database_url(database_url), poolclass=pool.NullPool)
    with engine.connect() as migration_connection:
        run_migrations(migration_connection)


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
