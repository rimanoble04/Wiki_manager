"""Repository-wide static parsing."""

from pathlib import Path

from services.parser.python_parser import parse_python_file
from services.parser.types import ModuleNode

SKIP_DIRS = {
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    ".pytest_cache",
    "node_modules",
    ".mypy_cache",
    ".ruff_cache",
}


def parse_repo(repo_path: Path) -> list[ModuleNode]:
    """Walk a repository and extract import information from Python files."""
    repo_root = repo_path.resolve()
    modules: list[ModuleNode] = []

    for file_path in sorted(_iter_python_files(repo_root)):
        relative_path = file_path.relative_to(repo_root).as_posix()
        imports = parse_python_file(file_path, repo_root)
        modules.append(ModuleNode(file_path=relative_path, imports=imports))

    return modules


def _iter_python_files(repo_root: Path) -> list[Path]:
    """Collect Python files under repo_root, skipping common non-source directories."""
    files: list[Path] = []

    for path in repo_root.rglob("*.py"):
        if not _is_within_repo(repo_root, path):
            continue
        if _is_in_skipped_dir(repo_root, path):
            continue
        files.append(path)

    return files


def _is_within_repo(repo_root: Path, path: Path) -> bool:
    try:
        path.resolve().relative_to(repo_root.resolve())
    except ValueError:
        return False
    return True


def _is_in_skipped_dir(repo_root: Path, path: Path) -> bool:
    relative_parts = path.relative_to(repo_root).parts
    return any(part in SKIP_DIRS for part in relative_parts)
