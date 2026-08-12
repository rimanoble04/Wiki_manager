"""SQLAlchemy implementation of repository persistence."""

from datetime import datetime

from sqlalchemy import delete, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from models.repo import Repo
from repositories.protocols import RepoRepositoryProtocol


class SqlAlchemyRepoRepository(RepoRepositoryProtocol):
    """Postgres-backed repository record access."""

    async def create(
        self,
        session: AsyncSession,
        url: str,
        owner: str,
        name: str,
        status: str = "queued",
    ) -> Repo:
        repo = Repo(url=url, owner=owner, name=name, status=status)
        session.add(repo)
        await session.flush()
        await session.refresh(repo)
        return repo

    async def get_by_id(self, session: AsyncSession, repo_id: int) -> Repo | None:
        result = await session.execute(select(Repo).where(Repo.id == repo_id))
        return result.scalar_one_or_none()

    async def get_by_url(self, session: AsyncSession, url: str) -> Repo | None:
        result = await session.execute(select(Repo).where(Repo.url == url))
        return result.scalar_one_or_none()

    async def update(
        self,
        session: AsyncSession,
        repo: Repo,
        *,
        last_indexed_sha: str | None = None,
        status: str | None = None,
    ) -> Repo:
        if last_indexed_sha is not None:
            repo.last_indexed_sha = last_indexed_sha
        if status is not None:
            repo.status = status
        await session.flush()
        await session.refresh(repo)
        return repo

    async def delete(self, session: AsyncSession, repo_id: int) -> None:
        repo = await self.get_by_id(session, repo_id)
        if repo is not None:
            await session.delete(repo)
            await session.flush()
