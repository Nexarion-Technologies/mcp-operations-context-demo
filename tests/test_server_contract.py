from __future__ import annotations

import ast
import tomllib
from pathlib import Path


def test_server_registers_only_three_read_tools():
    tree = ast.parse(Path("src/ops_context/server.py").read_text(encoding="utf-8"))
    tools = []
    for node in tree.body:
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        for decorator in node.decorator_list:
            if isinstance(decorator, ast.Call) and isinstance(decorator.func, ast.Attribute):
                if decorator.func.attr == "tool":
                    tools.append(node.name)
    assert tools == ["context_snapshot", "search", "fetch_document"]


def test_mcp_dependency_is_pinned_to_stable_major_line():
    project = tomllib.loads(Path("pyproject.toml").read_text(encoding="utf-8"))["project"]
    dependency = next(value for value in project["dependencies"] if value.startswith("mcp"))
    assert ">=1.27" in dependency
    assert "<2" in dependency
