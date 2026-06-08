from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash

from app.config.logger import logger
from app.constants.env import ENVS

password_hash_context = PasswordHash.recommended()


def hash_password(password: str) -> str:
    return password_hash_context.hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    return password_hash_context.verify(password, hashed_password)


def _build_payload(user_id: int, hours: int) -> dict:
    now = datetime.now(timezone.utc)
    return {
        "sub": str(user_id),
        "exp": now + timedelta(hours=hours),
        "iat": now,
    }


def generate_token(user_id: int) -> str:
    hours = int(ENVS["TOKEN_EXPIRATION_TIME"])
    return jwt.encode(
        _build_payload(user_id, hours),
        ENVS["SECRET_KEY"],
        algorithm=ENVS["ALGORITHM"],
    )


def generate_refresh_token(user_id: int) -> str:
    hours = int(ENVS.get("REFRESH_TOKEN_EXPIRATION_TIME", 168))
    return jwt.encode(
        _build_payload(user_id, hours),
        ENVS["SECRET_KEY"],
        algorithm=ENVS["ALGORITHM"],
    )


def verify_token(token: str) -> dict | None:
    try:
        return jwt.decode(
            token, ENVS["SECRET_KEY"], algorithms=[ENVS["ALGORITHM"]]
        )
    except jwt.ExpiredSignatureError:
        logger.warning("JWT token expired")
        return None
    except jwt.InvalidTokenError:
        logger.warning("Invalid JWT token")
        return None
