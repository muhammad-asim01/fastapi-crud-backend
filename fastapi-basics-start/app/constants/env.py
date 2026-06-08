import os

from dotenv import load_dotenv

load_dotenv()


def get_env(key: str) -> str:
    value = os.getenv(key)
    if not value:
        raise ValueError(f"Environment variable {key} is not set")
    return value.strip().strip('"').strip("'")


def _jwt_secret() -> str:
    value = os.getenv("JWT_SECRET") or os.getenv("SECRET_KEY")
    if not value:
        raise ValueError("Environment variable JWT_SECRET or SECRET_KEY is not set")
    return value.strip().strip('"').strip("'")


ENVS = {
    "DATABASE_URL": get_env("DATABASE_URL"),
    "SECRET_KEY": _jwt_secret(),
    "ALGORITHM": get_env("ALGORITHM"),
    "TOKEN_EXPIRATION_TIME": get_env("TOKEN_EXPIRATION_TIME"),
    "REFRESH_TOKEN_EXPIRATION_TIME": os.getenv("REFRESH_TOKEN_EXPIRATION_TIME", "168"),
    "REDIS_URL": get_env("REDIS_URL"),
    "RATE_LIMIT_REQUESTS": get_env("RATE_LIMIT_REQUESTS"),
}
