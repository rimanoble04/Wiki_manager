"""Integration tests for repository CRUD against Postgres."""

from datetime import datetime, timezone

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from repositories import (
    SqlAlchemyChangeLogRepository,
    SqlAlchemyDependencyEdgeRepository,
    SqlAlchemyModuleRepository,
    SqlAlchemyRepoRepository,
)


@pytest.mark.asyncio
async def test_repo_repository_crud(
    db_session: AsyncSession,
    repo_repository: SqlAlchemyRepoRepository,
) -> None:
    created = await repo_repository.create(
        db_session,
        url="https://github.com/octocat/Hello-World",
        owner="octocat",
        name="Hello-World",
        status="queued",
    )
    await db_session.flush()

    assert created.id is not None
    assert created.status == "queued"

    fetched = await repo_repository.get_by_id(db_session, created.id)
    assert fetched is not None
    assert fetched.url == "https://github.com/octocat/Hello-World"

    by_url = await repo_repository.get_by_url(
        db_session,
        "https://github.com/octocat/Hello-World",
    )
    assert by_url is not None
    assert by_url.id == created.id

    updated = await repo_repository.update(
        db_session,
        fetched,
        last_indexed_sha="abc123",
        status="indexed",
    )
    assert updated.last_indexed_sha == "abc123"
    assert updated.status == "indexed"

    await repo_repository.delete(db_session, created.id)
    assert await repo_repository.get_by_id(db_session, created.id) is None


@pytest.mark.asyncio
async def test_module_repository_upsert_is_idempotent(
    db_session: AsyncSession,
    repo_repository: SqlAlchemyRepoRepository,
    module_repository: SqlAlchemyModuleRepository,
) -> None:
    repo = await repo_repository.create(
        db_session,
        url="https://github.com/octocat/sample",
        owner="octocat",
        name="sample",
    )
    indexed_at = datetime(2026, 1, 1, tzinfo=timezone.utc)

    first = await module_repository.upsert(
        db_session,
        repo_id=repo.id,
        file_path="src/main.py",
        summary="first summary",
        indexed_at=indexed_at,
    )
    second = await module_repository.upsert(
        db_session,
        repo_id=repo.id,
        file_path="src/main.py",
        summary="updated summary",
        indexed_at=indexed_at,
    )

    modules = await module_repository.list_by_repo(db_session, repo.id)
    assert len(modules) == 1
    assert first.id == second.id
    assert second.summary == "updated summary"

    by_path = await module_repository.get_by_repo_and_path(
        db_session,
        repo.id,
        "src/main.py",
    )
    assert by_path is not None
    assert by_path.id == second.id


@pytest.mark.asyncio
async def test_dependency_edge_repository_upsert_is_idempotent(
    db_session: AsyncSession,
    repo_repository: SqlAlchemyRepoRepository,
    module_repository: SqlAlchemyModuleRepository,
    dependency_edge_repository: SqlAlchemyDependencyEdgeRepository,
) -> None:
    repo = await repo_repository.create(
        db_session,
        url="https://github.com/octocat/graph",
        owner="octocat",
        name="graph",
    )
    source = await module_repository.create(
        db_session,
        repo_id=repo.id,
        file_path="main.py",
    )
    target = await module_repository.create(
        db_session,
        repo_id=repo.id,
        file_path="utils.py",
    )

    first = await dependency_edge_repository.upsert(
        db_session,
        repo_id=repo.id,
        source_module_id=source.id,
        target_module_id=target.id,
    )
    second = await dependency_edge_repository.upsert(
        db_session,
        repo_id=repo.id,
        source_module_id=source.id,
        target_module_id=target.id,
    )

    edges = await dependency_edge_repository.list_by_repo(db_session, repo.id)
    assert len(edges) == 1
    assert first.id == second.id


@pytest.mark.asyncio
async def test_change_log_repository_create_and_list(
    db_session: AsyncSession,
    repo_repository: SqlAlchemyRepoRepository,
    module_repository: SqlAlchemyModuleRepository,
    change_log_repository: SqlAlchemyChangeLogRepository,
) -> None:
    repo = await repo_repository.create(
        db_session,
        url="https://github.com/octocat/changelog",
        owner="octocat",
        name="changelog",
    )
    module = await module_repository.create(
        db_session,
        repo_id=repo.id,
        file_path="app.py",
    )

    entry = await change_log_repository.create(
        db_session,
        repo_id=repo.id,
        sha="deadbeef",
        changed_files=["app.py"],
        affected_modules=[module.id],
    )
    assert entry.sha == "deadbeef"
    assert entry.changed_files == ["app.py"]
    assert entry.affected_modules == [module.id]

    entries = await change_log_repository.list_by_repo(db_session, repo.id)
    assert len(entries) == 1
    assert entries[0].id == entry.id
