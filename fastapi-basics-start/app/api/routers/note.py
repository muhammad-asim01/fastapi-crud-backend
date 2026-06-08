from datetime import datetime

import json
from typing import Annotated, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response, status
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.config.error_handler import handle_errors
from app.config.is_authenticate import get_current_user_id
from app.config.logger import logger
from app.config.rate_limiter import limiter
from app.constants.env import ENVS
from app.core.redis import clear_cache, create_cache, get_cache, redis_client
from app.database.note_modal import NoteModel
from app.schemas.note import NoteCreate, NoteResponse, NoteUpdate

router = APIRouter(prefix="/notes", tags=["notes"])


@router.post("/", response_model=NoteResponse, status_code=status.HTTP_201_CREATED)
@handle_errors
@limiter.limit(ENVS["RATE_LIMIT_REQUESTS"])
async def create_note(
    request: Request,
    response: Response,
    note: NoteCreate,
    user_id: Annotated[int, Depends(get_current_user_id)],
    db: Session = Depends(get_db),
):
    logger.info("Creating note for user_id=%s: %s", user_id, note.title)
    new_note = NoteModel(
        title=note.title,
        description=note.description,
        is_completed=note.is_completed,
        user_id=user_id,
    )
    db.add(new_note)
    db.commit()
    db.refresh(new_note)
    await clear_cache(cache_pattern=f"notes:user_{user_id}:*")
    return new_note


@router.get("/", response_model=list[NoteResponse], status_code=status.HTTP_200_OK)
@handle_errors
@limiter.limit(ENVS["RATE_LIMIT_REQUESTS"])
async def get_all_notes(
    request: Request,
    response: Response,
    user_id: Annotated[int, Depends(get_current_user_id)],
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
    order: str = Query(
        default="asc",
        description="Sort order by created_at: 'asc' or 'desc'",
        pattern="^(asc|desc)$",
    ),
    search: Optional[str] = Query(
        None, description="Search for notes by title or description"
    ),
    db: Session = Depends(get_db),
):
    logger.info(
        "Getting notes for user_id=%s skip=%s limit=%s order=%s search=%s",
        user_id,
        skip,
        limit,
        order,
        search,
    )

    cache_key = f"notes:user_{user_id}:skip_{skip}:limit_{limit}:order_{order}:search_{search}"
    cached= await get_cache(cache_key)

    if cached:
        logger.info(f"Returning cached notes with cache key: {cache_key}")
        response.headers["X-Cache"] = "HIT"
        return cached
    query = db.query(NoteModel).filter(NoteModel.user_id == user_id)
    if search:
        query = query.filter(
            NoteModel.title.ilike(f"%{search}%")
            | NoteModel.description.ilike(f"%{search}%")
        )
    if order == "desc":
        query = query.order_by(NoteModel.created_at.desc())
    else:
        query = query.order_by(NoteModel.created_at.asc())

    paginated_notes = query.offset(skip).limit(limit).all()
    logger.info("Returning %s notes", len(paginated_notes))

    # Translate model rows to list dict format
    serialized = [NoteResponse.model_validate(n).model_dump(mode="json") for n in paginated_notes]
    await create_cache(cache_key, serialized)
    return paginated_notes


@router.get("/{id}", response_model=NoteResponse, status_code=status.HTTP_200_OK)
@handle_errors
@limiter.limit(ENVS["RATE_LIMIT_REQUESTS"])
async def get_note_by_id(
    request: Request,
    id: int,
    user_id: Annotated[int, Depends(get_current_user_id)],
    db: Session = Depends(get_db),
):
    logger.info("Getting note id=%s for user_id=%s", id, user_id)
    note = (
        db.query(NoteModel)
        .filter(NoteModel.id == id, NoteModel.user_id == user_id)
        .first()
    )
    if not note:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Note not found"
        )

   
    return note


@router.put("/{id}", response_model=NoteResponse, status_code=status.HTTP_200_OK)
@handle_errors
@limiter.limit(ENVS["RATE_LIMIT_REQUESTS"])
async def update_note_by_id(
    request: Request,
    id: int,
    update_data: NoteUpdate,
    user_id: Annotated[int, Depends(get_current_user_id)],
    db: Session = Depends(get_db),
):
    note_to_update = (
        db.query(NoteModel)
        .filter(NoteModel.id == id, NoteModel.user_id == user_id)
        .first()
    )
    if not note_to_update:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Note not found"
        )

    clean_update = update_data.model_dump(exclude_unset=True)
    if not clean_update:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="No updates provided"
        )

    for field, value in clean_update.items():
        setattr(note_to_update, field, value)
    note_to_update.updated_at = datetime.now()

    db.commit()
    await clear_cache(cache_pattern=f"notes:user_{user_id}:*")
    db.refresh(note_to_update)
    return note_to_update


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
@handle_errors
@limiter.limit(ENVS["RATE_LIMIT_REQUESTS"])
async def delete_note_by_id(
    request: Request,
    id: int,
    user_id: Annotated[int, Depends(get_current_user_id)],
    db: Session = Depends(get_db),
):
    logger.info("Deleting note id=%s for user_id=%s", id, user_id)
    note_to_delete = (
        db.query(NoteModel)
        .filter(NoteModel.id == id, NoteModel.user_id == user_id)
        .first()
    )
    if not note_to_delete:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Note not found"
        )
    db.delete(note_to_delete)
    db.commit()
    await clear_cache(cache_pattern=f"notes:user_{user_id}:*")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
