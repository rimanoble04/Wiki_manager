"""Build a dependency graph from parsed module import data."""

from services.parser.python_parser import file_path_to_module_name
from services.parser.types import DependencyEdge, ModuleNode


def build_dependency_graph(modules: list[ModuleNode]) -> list[DependencyEdge]:
    """Resolve import strings into edges between files in the same repository."""
    module_name_to_path = {
        file_path_to_module_name(module.file_path): module.file_path
        for module in modules
    }

    edges: list[DependencyEdge] = []
    seen: set[tuple[str, str]] = set()

    for module in modules:
        for import_name in module.imports:
            target_path = _resolve_import_to_file(import_name, module_name_to_path)
            if target_path is None or target_path == module.file_path:
                continue

            key = (module.file_path, target_path)
            if key in seen:
                continue

            seen.add(key)
            edges.append(DependencyEdge(source=module.file_path, target=target_path))

    return sorted(edges, key=lambda edge: (edge.source, edge.target))


def _resolve_import_to_file(
    import_name: str,
    module_name_to_path: dict[str, str],
) -> str | None:
    """Map an import string to a file path using longest-prefix module matching."""
    parts = import_name.split(".")
    for end in range(len(parts), 0, -1):
        candidate = ".".join(parts[:end])
        if candidate in module_name_to_path:
            return module_name_to_path[candidate]
    return None
