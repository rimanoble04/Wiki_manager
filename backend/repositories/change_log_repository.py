"""SQLAlchemy implementation of change log persistence."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models.change_log import ChangeLog
from repositories.protocols import ChangeLogRepositoryProtocol


class SqlAlchemyChangeLogRepository(ChangeLogRepositoryProtocol):
    """Postgres-backed change log access."""

    async def create(
        self,
        session: AsyncSession,
        repo_id: int,
        sha: str,
        changed_files: list[str],
        affected_modules: list[int],
    ) -> ChangeLog:
        entry = ChangeLog(
            repo_id=repo_id,
            sha=sha,
            changed_files=changed_files,
            affected_modules=affected_modules,
        )
        session.add(entry)
        await session.flush()
        await session.refresh(entry)
        return entry

    async def list_by_repo(
        self,
        session: AsyncSession,
        repo_id: int,
    ) -> list[ChangeLog]:
        result = await session.execute(
            select(ChangeLog)
            .where(ChangeLog.repo_id == repo_id)
            .order_by(ChangeLog.created_at.desc())
        )
        return list(result.scalars().all())
