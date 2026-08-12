"""Pytest configuration and shared fixtures."""

import os
import subprocess
from collections.abc import AsyncGenerator
from pathlib import Path

import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from repositories import (
    SqlAlchemyChangeLogRepository,
    SqlAlchemyDependencyEdgeRepository,
    SqlAlchemyModuleRepository,
    SqlAlchemyRepoRepository,
)

BACKEND_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_TEST_DATABASE_URL = "postgresql+asyncpg://wiki:wiki@localhost:5432/wiki"


def _database_url() -> str:
    return os.environ.get("DATABASE_URL", DEFAULT_TEST_DATABASE_URL)


def _run_migrations(database_url: str) -> None:
    env = os.environ.copy()
    env["DATABASE_URL"] = database_url
    subprocess.run(
        ["alembic", "upgrade", "head"],
        cwd=BACKEND_ROOT,
        env=env,
        check=True,
    )


@pytest.fixture(scope="session")
def database_url() -> str:
    return _database_url()


@pytest.fixture(scope="session")
def run_migrations(database_url: str) -> None:
    _run_migrations(database_url)


@pytest_asyncio.fixture(scope="session", loop_scope="session")
async def db_engine(database_url: str, run_migrations: None) -> AsyncGenerator[AsyncEngine, None]:
    engine = create_async_engine(database_url, echo=False)
    yield engine
    await engine.dispose()


@pytest_asyncio.fixture
async def db_session(db_engine: AsyncEngine) -> AsyncGenerator[AsyncSession, None]:
    connection = await db_engine.connect()
    transaction = await connection.begin()
    session_factory = async_sessionmaker(
        bind=connection,
        expire_on_commit=False,
    )
    session = session_factory()

    try:
        yield session
    finally:
        await session.close()
        await transaction.rollback()
        await connection.close()


@pytest.fixture
def repo_repository() -> SqlAlchemyRepoRepository:
    return SqlAlchemyRepoRepository()


@pytest.fixture
def module_repository() -> SqlAlchemyModuleRepository:
    return SqlAlchemyModuleRepository()


@pytest.fixture
def dependency_edge_repository() -> SqlAlchemyDependencyEdgeRepository:
    return SqlAlchemyDependencyEdgeRepository()


@pytest.fixture
def change_log_repository() -> SqlAlchemyChangeLogRepository:
    return SqlAlchemyChangeLogRepository()
