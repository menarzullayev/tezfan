"""Smoke test: build.py is present and still defines its render helpers (it renders on import)."""

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_build_script_defines_its_helpers() -> None:
    tree = ast.parse((ROOT / "build.py").read_text(encoding="utf-8"))
    defined = {node.name for node in tree.body if isinstance(node, ast.FunctionDef)}
    assert {"shot", "logo", "frame", "chip", "tick"} <= defined
