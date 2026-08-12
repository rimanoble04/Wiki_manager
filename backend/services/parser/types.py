"""Domain types for static dependency analysis."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ModuleNode:
    """A source file and the import targets it references."""

    file_path: str
    imports: list[str]


@dataclass(frozen=True)
class DependencyEdge:
    """A resolved dependency from one module file to another within the repo."""

    source: str
    target: str
