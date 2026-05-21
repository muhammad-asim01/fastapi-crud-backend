from fastapi import FastAPI, Request

from app.api.routers.auth import router as auth_router
from app.api.routers.note import router as notes_router
from app.config.database import Base, engine
from app.config.migrations import ensure_notes_user_id_column
from app.config.rate_limiter import get_limiter, limiter

app = FastAPI(
    title="FastAPI Notes API",
    description="A simple notes API with JWT authentication",
    version="0.1.0",
)

Base.metadata.create_all(bind=engine)
ensure_notes_user_id_column()

get_limiter(app)


@app.get("/")
@limiter.limit("5/minute")
def read_root(request: Request):
    return {"Hello": "World"}


app.include_router(auth_router)
app.include_router(notes_router)
