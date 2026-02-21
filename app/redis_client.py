from redis.asyncio import Redis

from app.config import settings

redis: Redis | None = None


async def init_redis() -> Redis:
    global redis
    redis = Redis.from_url(settings.redis_url, decode_responses=True)
    # Verify connectivity
    await redis.ping()
    return redis


async def close_redis() -> None:
    global redis
    if redis is not None:
        await redis.aclose()
        redis = None


def get_redis() -> Redis:
    assert redis is not None, "Redis client is not initialised"
    return redis
