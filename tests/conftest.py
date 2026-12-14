import os

os.environ["POSTGRES_HOST"] = "localhost"
os.environ["POSTGRES_PORT"] = "5434"
os.environ["POSTGRES_DB"] = "schedule_test"

import pytest
from alembic import command
from alembic.config import Config
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.pool import NullPool

from src.config import settings
from src.api.main import app
from src.database.connection import get_db

engine = create_async_engine(settings.database_url, poolclass=NullPool)
TestSession = async_sessionmaker(engine, expire_on_commit=False)

@pytest.fixture(scope="session", autouse=True)
def migrate():
    command.upgrade(Config("alembic.ini"), "head")

@pytest.fixture
async def session():
    async with TestSession() as s:
        yield s
    async with engine.begin() as conn:
        await conn.execute(text("TRUNCATE users, slots RESTART IDENTITY CASCADE"))

@pytest.fixture
async def client(session):
    async def override_get_db():
        async with TestSession() as s:
            yield s

    app.dependency_overrides[get_db] = override_get_db
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c

    app.dependency_overrides.clear()