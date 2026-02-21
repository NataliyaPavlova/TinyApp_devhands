import logging
import random
import string
from contextlib import asynccontextmanager

from alembic import command
from alembic.config import Config as AlembicConfig
from fastapi import FastAPI
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database import get_session
from app.models import TestTable
from app.redis_client import close_redis, get_redis, init_redis
from app.routers import cache, db, health

logger = logging.getLogger(__name__)


def _run_migrations() -> None:
    """Run Alembic migrations synchronously at startup."""
    alembic_cfg = AlembicConfig("alembic.ini")
    command.upgrade(alembic_cfg, "head")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # ── Startup ──────────────────────────────────────────────
    logger.info("Running Alembic migrations …")
    _run_migrations()

    logger.info("Connecting to Redis …")
    await init_redis()

    # Seed the hardcoded cache key so /cache has something to return
    r = get_redis()
    await r.set(settings.cache_key, settings.cache_value)
    logger.info("Cached key '%s' = '%s'", settings.cache_key, settings.cache_value)

    async with get_session() as session:
        await seed_random_data(session, 10000)

    yield

    logger.info("Closing Redis …")
    await close_redis()

    # Dispose SQLAlchemy engine
    from app.database import engine

    await engine.dispose()
    logger.info("Shutdown complete.")


def create_app() -> FastAPI:
    app = FastAPI(title="Trivial Async App", lifespan=lifespan)
    app.include_router(health.router)
    app.include_router(cache.router)
    app.include_router(db.router)
    return app


app = create_app()



# --- HELPER: Seed Random Data ---
async def seed_random_data(session: AsyncSession, count: int = 100):
    """Generates random data and inserts it into the DB."""
    print(f"Seeding database with {count} random entries...")

    new_items = []
    for _ in range(count):
        # Generate a random string of 8 uppercase letters
        random_str = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
        item = TestTable(value=f"RandomValue_{random_str}")
        new_items.append(item)

    session.add_all(new_items)
    await session.commit()
    logger.info("Seeding complete.")