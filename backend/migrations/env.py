from alembic import context

from app.db.engine import database_engine, transaction
from app.db.runtime import Base


def migrate(connection):
    context.configure(connection=connection, target_metadata=Base.metadata,
                      transactional_ddl=True, render_as_batch=True)
    with context.begin_transaction():
        context.run_migrations()


if context.is_offline_mode():
    raise RuntimeError("Use an online connection to enforce SQLite transaction settings")

provided = context.config.attributes.get("connection")
if provided is not None:
    migrate(provided)
else:
    engine = database_engine()
    try:
        with transaction(engine, write=True) as connection:
            migrate(connection)
    finally:
        engine.dispose()
