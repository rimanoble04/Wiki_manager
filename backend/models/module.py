"""Indexed source module ORM model."""

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.base import Base


class Module(Base):
    """A source file indexed within a repository."""

    __tablename__ = "modules"
    __table_args__ = (
        UniqueConstraint("repo_id", "file_path", name="uq_modules_repo_id_file_path"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    repo_id: Mapped[int] = mapped_column(
        ForeignKey("repos.id", ondelete="CASCADE"),
        nullable=False,
    )
    file_path: Mapped[str] = mapped_column(String(1024), nullable=False)
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    indexed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    repo: Mapped["Repo"] = relationship("Repo", back_populates="modules")
    outgoing_edges: Mapped[list["DependencyEdge"]] = relationship(
        "DependencyEdge",
        back_populates="source_module",
        foreign_keys="DependencyEdge.source_module_id",
    )
    incoming_edges: Mapped[list["DependencyEdge"]] = relationship(
        "DependencyEdge",
        back_populates="target_module",
        foreign_keys="DependencyEdge.target_module_id",
    )
