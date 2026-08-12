"""Repository (GitHub repo) ORM model."""

from datetime import datetime

from sqlalchemy import DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.base import Base


class Repo(Base):
    """A GitHub repository tracked by the wiki indexer."""

    __tablename__ = "repos"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    url: Mapped[str] = mapped_column(String(512), unique=True, nullable=False)
    owner: Mapped[str] = mapped_column(String(255), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    last_indexed_sha: Mapped[str | None] = mapped_column(String(40), nullable=True)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="queued")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    modules: Mapped[list["Module"]] = relationship(
        "Module",
        back_populates="repo",
        cascade="all, delete-orphan",
    )
    dependency_edges: Mapped[list["DependencyEdge"]] = relationship(
        "DependencyEdge",
        back_populates="repo",
        cascade="all, delete-orphan",
    )
    change_log_entries: Mapped[list["ChangeLog"]] = relationship(
        "ChangeLog",
        back_populates="repo",
        cascade="all, delete-orphan",
    )
