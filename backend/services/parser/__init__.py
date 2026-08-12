"""Static analysis parser for extracting module dependencies from a repository."""

from services.parser.graph import build_dependency_graph
from services.parser.repo_parser import parse_repo
from services.parser.types import DependencyEdge, ModuleNode

__all__ = [
    "DependencyEdge",
    "ModuleNode",
    "build_dependency_graph",
    "parse_repo",
]
