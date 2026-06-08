from sqlalchemy import inspect, text

from app.config.database import engine
from app.config.logger import logger


def ensure_notes_user_id_column() -> None:
    """Add notes.user_id if the table predates per-user notes."""
    inspector = inspect(engine)
    if "notes" not in inspector.get_table_names():
        return

    column_names = {col["name"] for col in inspector.get_columns("notes")}
    if "user_id" in column_names:
        return

    logger.info("Adding notes.user_id column (schema migration)")
    with engine.begin() as conn:
        conn.execute(
            text(
                "ALTER TABLE notes ADD COLUMN user_id INTEGER "
                "REFERENCES users(id) ON DELETE CASCADE"
            )
        )
        conn.execute(
            text(
                "UPDATE notes SET user_id = (SELECT id FROM users ORDER BY id LIMIT 1) "
                "WHERE user_id IS NULL"
            )
        )
        conn.execute(text("ALTER TABLE notes ALTER COLUMN user_id SET NOT NULL"))
