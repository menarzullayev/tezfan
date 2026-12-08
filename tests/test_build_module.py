"""Smoke test: the build module is present and still defines its render helpers.

It renders on import, so it is only parsed here.
"""

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_build_module_defines_its_helpers() -> None:
    source = ROOT / "src/tezfan/modules/assets/build.py"
    tree = ast.parse(source.read_text(encoding="utf-8"))
    defined = {node.name for node in tree.body if isinstance(node, ast.FunctionDef)}
    assert {"shot", "logo", "frame", "chip", "tick"} <= defined
