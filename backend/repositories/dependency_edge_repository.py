"""SQLAlchemy implementation of dependency edge persistence."""

from sqlalchemy import delete, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from models.dependency_edge import DependencyEdge
from repositories.protocols import DependencyEdgeRepositoryProtocol


class SqlAlchemyDependencyEdgeRepository(DependencyEdgeRepositoryProtocol):
    """Postgres-backed dependency edge access."""

    async def create(
        self,
        session: AsyncSession,
        repo_id: int,
        source_module_id: int,
        target_module_id: int,
    ) -> DependencyEdge:
        edge = DependencyEdge(
            repo_id=repo_id,
            source_module_id=source_module_id,
            target_module_id=target_module_id,
        )
        session.add(edge)
        await session.flush()
        await session.refresh(edge)
        return edge

    async def upsert(
        self,
        session: AsyncSession,
        repo_id: int,
        source_module_id: int,
        target_module_id: int,
    ) -> DependencyEdge:
        stmt = insert(DependencyEdge).values(
            repo_id=repo_id,
            source_module_id=source_module_id,
            target_module_id=target_module_id,
        ).on_conflict_do_nothing(
            constraint="uq_dependency_edges_repo_source_target",
        )
        await session.execute(stmt)
        await session.flush()

        result = await session.execute(
            select(DependencyEdge).where(
                DependencyEdge.repo_id == repo_id,
                DependencyEdge.source_module_id == source_module_id,
                DependencyEdge.target_module_id == target_module_id,
            )
        )
        edge = result.scalar_one_or_none()
        if edge is None:
            raise RuntimeError("Dependency edge upsert failed to persist row")
        return edge

    async def list_by_repo(
        self,
        session: AsyncSession,
        repo_id: int,
    ) -> list[DependencyEdge]:
        result = await session.execute(
            select(DependencyEdge).where(DependencyEdge.repo_id == repo_id)
        )
        return list(result.scalars().all())

    async def delete_by_repo(self, session: AsyncSession, repo_id: int) -> None:
        await session.execute(
            delete(DependencyEdge).where(DependencyEdge.repo_id == repo_id)
        )
        await session.flush()
