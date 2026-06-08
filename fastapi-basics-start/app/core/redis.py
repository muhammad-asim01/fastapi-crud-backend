import json
from fastapi import HTTPException
import redis.asyncio as async_redis
from app.constants.env import ENVS
from app.config.logger import logger

redis_client = async_redis.from_url(
    ENVS["REDIS_URL"],
    decode_responses=True,
)


# 1. CREATE CACHE
async def create_cache(cache_key: str, data: dict):
    """Serializes and saves a payload with a 1-hour expiration time."""
    try:
        await redis_client.setex(cache_key, 3600, json.dumps(data))
    except Exception as e:
        logger.error(f"Error creating cache: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {e}")


# 2. GET CACHE
async def get_cache(cache_key: str):
    """Retrieves and parses a cached JSON string back into a Python object."""
    try:
       cached = await redis_client.get(cache_key)
       return json.loads(cached) if cached else None
    except Exception as e:
       logger.error(f"Error getting cache: {e}")
       raise HTTPException(status_code=500, detail=f"Internal server error: {e}")


# 3. CLEAR CACHE PATTERN (Industrial Cache-Buster Fix)
async def clear_cache(cache_pattern: str):
    """
    Scans and deletes ALL keys matching a specific pattern sequence.
    Example input: 'notes:user_5:*'
    """
    try:
        keys_to_delete = []

        logger.info(f"Clearing cache with pattern: {cache_pattern}")

        # scan_iter handles streaming millions of keys without locking up Redis memory
        async for key in redis_client.scan_iter(match=cache_pattern):
            keys_to_delete.append(key)

        if keys_to_delete:
            await redis_client.delete(*keys_to_delete)
            logger.info(
                f"♻️ CACHE BUSTED: Successfully dropped {len(keys_to_delete)} keys matching pattern: {cache_pattern}"
            )
    except Exception as e:
        logger.error(f"Error clearing cache: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {e}")
