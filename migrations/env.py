import os
from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool

from backend.database import Base
from backend.environment import configured_database
from backend import models  # noqa: F401 - registers model metadata

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

config.set_main_option(
    "sqlalchemy.url",
    configured_database().replace("%", "%%"),
)
target_metadata = Base.metadata


def run_migrations_offline():
    context.configure(
        url=config.get_main_option("sqlalchemy.url"),
        target_metadata=target_metadata,
        literal_binds=True,
        compare_type=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():
    connectable = engine_from_config(
        config.get_section(config.config_ini_section),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        if connection.dialect.name != "sqlite":
            context.configure(connection=connection, target_metadata=target_metadata, compare_type=True)
            with context.begin_transaction():
                context.run_migrations()
            return

        # SQLite batch ALTER rebuilds referenced tables. Keeping FK actions on
        # during DROP could cascade-delete legitimate child records. This one
        # dedicated migration connection gets a guarded, transactional exception;
        # normal application/test connections always retain foreign_keys=ON.
        if connection.exec_driver_sql("PRAGMA foreign_key_check").fetchone():
            raise RuntimeError("Existing SQLite foreign-key violations; review before migrating")
        connection.commit()
        connection.exec_driver_sql("PRAGMA foreign_keys=OFF")
        connection.commit()
        try:
            if connection.exec_driver_sql("PRAGMA foreign_keys").scalar() != 0:
                raise RuntimeError("Cannot safely enter SQLite batch migration mode")
            connection.commit()
            # Explicit BEGIN makes SQLite DDL transactional even under the
            # sqlite3 driver's legacy transaction-control mode.
            with connection.begin():
                connection.exec_driver_sql("BEGIN IMMEDIATE")
                context.configure(
                    connection=connection, target_metadata=target_metadata,
                    compare_type=True, transactional_ddl=True,
                )
                with context.begin_transaction():
                    context.run_migrations()
                if connection.exec_driver_sql("PRAGMA foreign_key_check").fetchone():
                    raise RuntimeError("Migration produced SQLite foreign-key violations; rolling back")
        finally:
            if connection.in_transaction():
                connection.rollback()
            connection.exec_driver_sql("PRAGMA foreign_keys=ON")
            if connection.exec_driver_sql("PRAGMA foreign_keys").scalar() != 1:
                raise RuntimeError("Could not restore SQLite foreign-key enforcement")
            connection.commit()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
