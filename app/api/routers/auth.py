from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.config.error_handler import handle_errors
from app.config.is_authenticate import get_current_user_id
from app.config.logger import logger
from app.config.rate_limiter import limiter
from app.constants.env import ENVS
from app.database.auth_modal import UserModel
from app.schemas.auth import (
    UserCreate,
    UserLogin,
    UserLoginResponse,
    UserRefreshTokenResponse,
    UserRegisterResponse,
)
from app.core.security import (
    generate_refresh_token,
    generate_token,
    hash_password,
    verify_password,
)

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/register",
    response_model=UserRegisterResponse,
    status_code=status.HTTP_201_CREATED,
)
@handle_errors
@limiter.limit(ENVS["RATE_LIMIT_REQUESTS"])
async def register(request: Request, user: UserCreate, db: Session = Depends(get_db)):
    logger.info("Registering user: %s", user.email)

    existing_user = db.query(UserModel).filter(UserModel.email == user.email).first()
    if existing_user:
        logger.error("User already exists: %s", user.email)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="User already exists"
        )

    new_user = UserModel(
        username=user.username,
        email=user.email,
        password=hash_password(user.password),
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


@router.post("/login", response_model=UserLoginResponse, status_code=status.HTTP_200_OK)
@handle_errors
@limiter.limit(ENVS["RATE_LIMIT_REQUESTS"])
async def login(
    request: Request,
    credentials: UserLogin,
    db: Session = Depends(get_db),
):
    logger.info("Login attempt for user: %s", credentials.email)

    user = db.query(UserModel).filter(UserModel.email == credentials.email).first()
    if not user or not verify_password(credentials.password, user.password):
        logger.warning("Login failed for: %s", credentials.email)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    new_access_token = generate_token(user.id)
    new_refresh_token = generate_refresh_token(user.id)

    user.access_token = new_access_token
    user.refresh_token = new_refresh_token
    db.commit()
    db.refresh(user)

    return UserLoginResponse(
        id=user.id,
        username=user.username,
        email=user.email,
        access_token=new_access_token,
        refresh_token=new_refresh_token,
        created_at=user.created_at,
        updated_at=user.updated_at,
    )


@router.post(
    "/refresh-token",
    response_model=UserRefreshTokenResponse,
    status_code=status.HTTP_200_OK,
)
@handle_errors
@limiter.limit(ENVS["RATE_LIMIT_REQUESTS"])
async def refresh_token(
    request: Request,
    user_id: Annotated[int, Depends(get_current_user_id)],
    db: Session = Depends(get_db),
):
    logger.info("Refreshing token for user_id=%s", user_id)
    user = db.query(UserModel).filter(UserModel.id == user_id).first()
    if not user:
        logger.error("User not found: %s", user_id)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
        )

    new_access_token = generate_token(user.id)
    user.access_token = new_access_token
    db.commit()
    db.refresh(user)
    return UserRefreshTokenResponse(
        access_token=new_access_token,
        refresh_token=user.refresh_token,
    )


@router.post("/logout", status_code=status.HTTP_200_OK)
@handle_errors
@limiter.limit(ENVS["RATE_LIMIT_REQUESTS"])
async def logout(
    request: Request,
    user_id: Annotated[int, Depends(get_current_user_id)],
    db: Session = Depends(get_db),
):
    logger.info("Logging out user_id=%s", user_id)
    user = db.query(UserModel).filter(UserModel.id == user_id).first()
    if not user:
        logger.error("User not found: %s", user_id)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
        )

    user.access_token = None
    user.refresh_token = None
    db.commit()
    db.refresh(user)
    return Response(status_code=status.HTTP_200_OK)
