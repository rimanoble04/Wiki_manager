"""Tests for the static Python parser and dependency graph builder."""

from pathlib import Path

from services.parser import build_dependency_graph, parse_repo
from services.parser.python_parser import extract_imports, file_path_to_module_name

FIXTURE_REPO = Path(__file__).parent / "fixtures" / "sample_repo"


def test_file_path_to_module_name() -> None:
    assert file_path_to_module_name("main.py") == "main"
    assert file_path_to_module_name("utils/helpers.py") == "utils.helpers"
    assert file_path_to_module_name("models/__init__.py") == "models"


def test_extract_imports_from_source() -> None:
    source = """
from utils.helpers import format_name
from models.user import User
import os
"""
    imports = extract_imports(source, "main")

    assert imports == ["utils.helpers", "models.user", "os"]


def test_parse_repo_returns_all_python_modules() -> None:
    modules = parse_repo(FIXTURE_REPO)
    file_paths = {module.file_path for module in modules}

    assert file_paths == {
        "main.py",
        "models/user.py",
        "utils/helpers.py",
    }


def test_parse_repo_extracts_imports_per_module() -> None:
    modules = parse_repo(FIXTURE_REPO)
    imports_by_file = {module.file_path: module.imports for module in modules}

    assert imports_by_file["main.py"] == ["utils.helpers", "models.user"]
    assert imports_by_file["utils/helpers.py"] == ["models.user"]
    assert imports_by_file["models/user.py"] == []


def test_build_dependency_graph_resolves_internal_edges() -> None:
    modules = parse_repo(FIXTURE_REPO)
    edges = build_dependency_graph(modules)
    edge_pairs = {(edge.source, edge.target) for edge in edges}

    assert edge_pairs == {
        ("main.py", "utils/helpers.py"),
        ("main.py", "models/user.py"),
        ("utils/helpers.py", "models/user.py"),
    }


def test_build_dependency_graph_ignores_unresolved_imports() -> None:
    from services.parser.types import ModuleNode

    modules = [
        ModuleNode(file_path="main.py", imports=["os", "utils.helpers"]),
        ModuleNode(file_path="utils/helpers.py", imports=[]),
    ]
    edges = build_dependency_graph(modules)
    edge_pairs = {(edge.source, edge.target) for edge in edges}

    assert edge_pairs == {("main.py", "utils/helpers.py")}


def test_parse_repo_rejects_path_outside_repo(tmp_path: Path) -> None:
    repo_root = tmp_path / "repo"
    repo_root.mkdir()
    outside = tmp_path / "outside.py"
    outside.write_text("print('hi')\n", encoding="utf-8")

    modules = parse_repo(repo_root)

    assert modules == []
