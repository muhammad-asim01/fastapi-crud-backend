from sqlmodel import SQLModel

from db.modal import Task  # noqa: F401 — register model with metadata
from db.session import engine
from utils.logger import logger


async def create_db_and_tables():
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)
    logger.info("Database tables created successfully")
