from fastapi import APIRouter
from api.v1.routes import health_endpoints
from api.v1.routes import task_endpoints

router = APIRouter()

router.include_router(health_endpoints.router, prefix="/health", tags=["health"])
router.include_router(task_endpoints.router, prefix="/tasks", tags=["tasks"])