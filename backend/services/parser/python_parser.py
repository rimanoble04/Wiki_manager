"""Python-specific AST import extraction."""

import ast
from pathlib import Path


def extract_imports(source: str, module_name: str) -> list[str]:
    """Return dotted module names imported by a Python source file."""
    tree = ast.parse(source, filename=module_name)
    imports: list[str] = []

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.append(alias.name)
        elif isinstance(node, ast.ImportFrom):
            if node.module is None and node.level == 0:
                continue

            resolved = _resolve_import_from(node.module, node.level, module_name)
            if resolved:
                imports.append(resolved)

    return _deduplicate_preserve_order(imports)


def parse_python_file(file_path: Path, repo_root: Path) -> list[str]:
    """Read a Python file and extract its import targets."""
    relative_path = file_path.relative_to(repo_root).as_posix()
    module_name = file_path_to_module_name(relative_path)
    source = file_path.read_text(encoding="utf-8")
    return extract_imports(source, module_name)


def file_path_to_module_name(relative_path: str) -> str:
    """Convert a repo-relative file path to a Python module name."""
    path = Path(relative_path)

    if path.name == "__init__.py":
        parts = path.parent.parts
        return ".".join(parts)

    return ".".join(path.with_suffix("").parts)


def _resolve_import_from(
    module: str | None,
    level: int,
    current_module: str,
) -> str | None:
    """Resolve an ImportFrom node to a dotted module name."""
    if level == 0:
        return module

    package_parts = current_module.split(".")
    if not package_parts or package_parts == [""]:
        parent_parts: list[str] = []
    else:
        parent_parts = package_parts[:-1]

    up_levels = level - 1
    if up_levels > len(parent_parts):
        return None

    base_parts = parent_parts[: len(parent_parts) - up_levels]
    if module:
        return ".".join([*base_parts, module]) if base_parts else module

    return ".".join(base_parts) if base_parts else None


def _deduplicate_preserve_order(items: list[str]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for item in items:
        if item not in seen:
            seen.add(item)
            result.append(item)
    return result
