"""Module dependency edge ORM model."""

from sqlalchemy import ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.base import Base


class DependencyEdge(Base):
    """A resolved import dependency between two modules in a repository."""

    __tablename__ = "dependency_edges"
    __table_args__ = (
        UniqueConstraint(
            "repo_id",
            "source_module_id",
            "target_module_id",
            name="uq_dependency_edges_repo_source_target",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    repo_id: Mapped[int] = mapped_column(
        ForeignKey("repos.id", ondelete="CASCADE"),
        nullable=False,
    )
    source_module_id: Mapped[int] = mapped_column(
        ForeignKey("modules.id", ondelete="CASCADE"),
        nullable=False,
    )
    target_module_id: Mapped[int] = mapped_column(
        ForeignKey("modules.id", ondelete="CASCADE"),
        nullable=False,
    )

    repo: Mapped["Repo"] = relationship("Repo", back_populates="dependency_edges")
    source_module: Mapped["Module"] = relationship(
        "Module",
        back_populates="outgoing_edges",
        foreign_keys=[source_module_id],
    )
    target_module: Mapped["Module"] = relationship(
        "Module",
        back_populates="incoming_edges",
        foreign_keys=[target_module_id],
    )
