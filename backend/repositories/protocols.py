"""Repository persistence protocol definitions."""

from datetime import datetime
from typing import Protocol

from models.change_log import ChangeLog
from models.dependency_edge import DependencyEdge
from models.module import Module
from models.repo import Repo
from sqlalchemy.ext.asyncio import AsyncSession


class RepoRepositoryProtocol(Protocol):
    """Persistence contract for GitHub repository records."""

    async def create(
        self,
        session: AsyncSession,
        url: str,
        owner: str,
        name: str,
        status: str = "queued",
    ) -> Repo:
        """Insert a new repository row."""
        ...

    async def get_by_id(self, session: AsyncSession, repo_id: int) -> Repo | None:
        """Fetch a repository by primary key."""
        ...

    async def get_by_url(self, session: AsyncSession, url: str) -> Repo | None:
        """Fetch a repository by canonical URL."""
        ...

    async def update(
        self,
        session: AsyncSession,
        repo: Repo,
        *,
        last_indexed_sha: str | None = None,
        status: str | None = None,
    ) -> Repo:
        """Update mutable repository fields."""
        ...

    async def delete(self, session: AsyncSession, repo_id: int) -> None:
        """Delete a repository and cascaded children."""
        ...


class ModuleRepositoryProtocol(Protocol):
    """Persistence contract for indexed module records."""

    async def create(
        self,
        session: AsyncSession,
        repo_id: int,
        file_path: str,
        summary: str | None = None,
        indexed_at: datetime | None = None,
    ) -> Module:
        """Insert a new module row."""
        ...

    async def upsert(
        self,
        session: AsyncSession,
        repo_id: int,
        file_path: str,
        summary: str | None = None,
        indexed_at: datetime | None = None,
    ) -> Module:
        """Insert or update a module keyed by repo_id and file_path."""
        ...

    async def get_by_id(self, session: AsyncSession, module_id: int) -> Module | None:
        """Fetch a module by primary key."""
        ...

    async def get_by_repo_and_path(
        self,
        session: AsyncSession,
        repo_id: int,
        file_path: str,
    ) -> Module | None:
        """Fetch a module by repository and file path."""
        ...

    async def list_by_repo(self, session: AsyncSession, repo_id: int) -> list[Module]:
        """Return all modules for a repository."""
        ...

    async def delete(self, session: AsyncSession, module_id: int) -> None:
        """Delete a module row."""
        ...


class DependencyEdgeRepositoryProtocol(Protocol):
    """Persistence contract for module dependency edges."""

    async def create(
        self,
        session: AsyncSession,
        repo_id: int,
        source_module_id: int,
        target_module_id: int,
    ) -> DependencyEdge:
        """Insert a dependency edge."""
        ...

    async def upsert(
        self,
        session: AsyncSession,
        repo_id: int,
        source_module_id: int,
        target_module_id: int,
    ) -> DependencyEdge:
        """Insert or ignore an existing dependency edge."""
        ...

    async def list_by_repo(
        self,
        session: AsyncSession,
        repo_id: int,
    ) -> list[DependencyEdge]:
        """Return all dependency edges for a repository."""
        ...

    async def delete_by_repo(self, session: AsyncSession, repo_id: int) -> None:
        """Delete all edges for a repository."""
        ...


class ChangeLogRepositoryProtocol(Protocol):
    """Persistence contract for re-index change log entries."""

    async def create(
        self,
        session: AsyncSession,
        repo_id: int,
        sha: str,
        changed_files: list[str],
        affected_modules: list[int],
    ) -> ChangeLog:
        """Append a change log entry."""
        ...

    async def list_by_repo(
        self,
        session: AsyncSession,
        repo_id: int,
    ) -> list[ChangeLog]:
        """Return change log entries for a repository, newest first."""
        ...
