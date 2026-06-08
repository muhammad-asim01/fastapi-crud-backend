from fastapi import FastAPI
from core.config import settings
from utils.logger import logger
from api.v1.router import router as api_v1_router
from contextlib import asynccontextmanager
from db.init import create_db_and_tables


@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_db_and_tables()
    yield
    
app = FastAPI(title=settings.PROJECT_NAME, lifespan=lifespan)

app.include_router(api_v1_router, prefix=settings.API_V1_STR)





if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
