from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/testdb"
    # alembic needs the sync-style URL for its own connection (we override in env.py)
    database_url_sync: str = "postgresql://postgres:postgres@localhost:5432/testdb"
    redis_url: str = "redis://localhost:6379/0"

    # hardcoded redis key used by /cache
    cache_key: str = "my_hardcoded_key"
    cache_value: str = "hello-from-cache"

    class Config:
        env_file = ".env"

settings = Settings()
