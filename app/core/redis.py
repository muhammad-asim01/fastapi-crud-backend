import redis
from app.constants.env import ENVS

redis_client = redis.Redis.from_url(
    ENVS["REDIS_URL"],
    decode_responses=True,
)