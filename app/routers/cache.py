from fastapi import APIRouter, Depends
from redis.asyncio import Redis

from app.config import settings
from app.redis_client import get_redis

router = APIRouter(tags=["cache"])


@router.get("/cache")
async def get_cached_value(r: Redis = Depends(get_redis)):
    value = await r.get(settings.cache_key)
    return {"cached_value": value}