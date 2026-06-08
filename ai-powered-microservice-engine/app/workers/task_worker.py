import asyncio
from datetime import datetime
from uuid import UUID

from sqlmodel import select

from db.modal import Task, TaskStatus
from db.session import async_session
from services.llm_service import get_completion
from utils.logger import logger


async def process_ai_task(task_id: str, text: str):
    async with async_session() as db:
        task = None

        try:
            result = await db.exec(select(Task).where(Task.id == UUID(task_id)))
            task = result.first()

            if not task:
                return

            task.status = TaskStatus.PROCESSING
            task.updated_at = datetime.utcnow()
            db.add(task)
            await db.commit()

            llm_result = await asyncio.to_thread(
                get_completion,
                [{"role": "user", "content": text}],
            )

            task.status = TaskStatus.COMPLETED
            task.result = llm_result
            task.updated_at = datetime.utcnow()
            db.add(task)
            await db.commit()

        except Exception as e:
            logger.exception(e)

            if task:
                task.status = TaskStatus.FAILED
                task.error_message = str(e)
                task.updated_at = datetime.utcnow()
                db.add(task)
                await db.commit()
