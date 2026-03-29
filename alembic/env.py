from __future__ import annotations

import os
from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool

from joi_delivery.config import get_database_url
from joi_delivery.db.models import Base


# Alembic Config object
config = context.config

# Interpret the config file for Python logging.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)


target_metadata = Base.metadata


def _set_sqlalchemy_url_from_env() -> None:
    # Alembic reads `sqlalchemy.url` from alembic.ini via `engine_from_config`.
    # We override it so `DATABASE_URL` works consistently for Postgres.
    db_url = os.getenv("DATABASE_URL") or get_database_url()
    config.set_main_option("sqlalchemy.url", db_url)


def run_migrations_offline() -> None:
    _set_sqlalchemy_url_from_env()
    url = config.get_main_option("sqlalchemy.url")

    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    _set_sqlalchemy_url_from_env()
    connectable = engine_from_config(
        config.get_section(config.config_ini_section) or {},
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()

