"""SQLAlchemy implementation of module persistence."""

from datetime import datetime

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from models.module import Module
from repositories.protocols import ModuleRepositoryProtocol


class SqlAlchemyModuleRepository(ModuleRepositoryProtocol):
    """Postgres-backed module record access."""

    async def create(
        self,
        session: AsyncSession,
        repo_id: int,
        file_path: str,
        summary: str | None = None,
        indexed_at: datetime | None = None,
    ) -> Module:
        module = Module(
            repo_id=repo_id,
            file_path=file_path,
            summary=summary,
            indexed_at=indexed_at,
        )
        session.add(module)
        await session.flush()
        await session.refresh(module)
        return module

    async def upsert(
        self,
        session: AsyncSession,
        repo_id: int,
        file_path: str,
        summary: str | None = None,
        indexed_at: datetime | None = None,
    ) -> Module:
        stmt = insert(Module).values(
            repo_id=repo_id,
            file_path=file_path,
            summary=summary,
            indexed_at=indexed_at,
        ).on_conflict_do_update(
            constraint="uq_modules_repo_id_file_path",
            set_={
                "summary": summary,
                "indexed_at": indexed_at,
            },
        ).returning(Module)

        result = await session.execute(stmt)
        module = result.scalar_one()
        await session.refresh(module)
        return module

    async def get_by_id(self, session: AsyncSession, module_id: int) -> Module | None:
        result = await session.execute(select(Module).where(Module.id == module_id))
        return result.scalar_one_or_none()

    async def get_by_repo_and_path(
        self,
        session: AsyncSession,
        repo_id: int,
        file_path: str,
    ) -> Module | None:
        result = await session.execute(
            select(Module).where(
                Module.repo_id == repo_id,
                Module.file_path == file_path,
            )
        )
        return result.scalar_one_or_none()

    async def list_by_repo(self, session: AsyncSession, repo_id: int) -> list[Module]:
        result = await session.execute(
            select(Module)
            .where(Module.repo_id == repo_id)
            .order_by(Module.file_path)
        )
        return list(result.scalars().all())

    async def delete(self, session: AsyncSession, module_id: int) -> None:
        module = await self.get_by_id(session, module_id)
        if module is not None:
            await session.delete(module)
            await session.flush()
