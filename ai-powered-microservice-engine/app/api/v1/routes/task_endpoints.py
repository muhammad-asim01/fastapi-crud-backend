from uuid import UUID
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlmodel.ext.asyncio.session import AsyncSession

from db.modal import Task, TaskStatus
from db.session import get_session
from workers.task_worker import process_ai_task
from utils.logger import logger
from sqlmodel import select


router = APIRouter()


@router.post("/")
async def create_task(
    text: str,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_session),
):
    task = Task(text=text, status=TaskStatus.PENDING)

    db.add(task)
    await db.commit()
    await db.refresh(task)

    background_tasks.add_task(process_ai_task, str(task.id), text)

    return {"task_id": str(task.id)}


@router.get("/{task_id}")
async def get_task(task_id: str, db: AsyncSession = Depends(get_session)):
    try:
        result = await db.exec(select(Task).where(Task.id == UUID(task_id)))
        task = result.first()

        if not task:
            raise HTTPException(status_code=404, detail="Task not found")

        return {
            "task_id": str(task.id),
            "text": task.text,
            "status": task.status,
            "result": task.result,
            "error_message": task.error_message,
            "created_at": task.created_at,
            "updated_at": task.updated_at,
        }
    except Exception as e:
        logger.exception(e)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/")
async def get_tasks(db: AsyncSession = Depends(get_session)):
    try:
        result = await db.exec(select(Task))
        tasks = result.all()

        return [
            {
                "task_id": str(task.id),
                "text": task.text,
                "status": task.status,
                "result": task.result,
                "error_message": task.error_message,
            }
            for task in tasks
        ]
    except Exception as e:
        logger.exception(e)
        raise HTTPException(status_code=500, detail=str(e))
