"""Fake Telegram MCP client and a sandbox for the publishing scripts.

The scripts post to a public channel when they run. Tests never run them against the real
client: `tgsolver.mcp_client` is replaced by a recorder, and the scripts run in a temporary folder.
"""

import json
import os
import runpy
import shutil
import sys
import types
from pathlib import Path
from typing import Any, ClassVar

ROOT = Path(__file__).resolve().parents[1]
GOLDEN = Path(__file__).resolve().parent / "golden"


class RecordingClient:
    calls: ClassVar[list[tuple[str, dict[str, Any]]]] = []
    posted: ClassVar[list[dict[str, Any]]] = []

    def __init__(self, server: str) -> None:
        self.server = server

    def call(self, tool: str, args: dict[str, Any], timeout: int = 0) -> dict[str, Any]:
        RecordingClient.calls.append((tool, args))
        if tool in ("send_message", "send_album"):
            text = str(args.get("message") or args.get("caption") or "")
            message = {"id": len(RecordingClient.posted) + 1, "text": text}
            RecordingClient.posted.append(message)
            return {"id": message["id"], "ok": True}
        if tool == "list_messages":
            return {"results": list(RecordingClient.posted)}
        if tool == "get_pinned_messages":
            return {"results": []}
        return {"ok": True}

    def close(self) -> None:
        return None


def install_fake_client(monkeypatch: Any) -> None:
    RecordingClient.calls = []
    RecordingClient.posted = []
    package = types.ModuleType("tgsolver")
    module = types.ModuleType("tgsolver.mcp_client")
    module.McpClient = RecordingClient  # type: ignore[attr-defined]
    package.mcp_client = module  # type: ignore[attr-defined]
    monkeypatch.setitem(sys.modules, "tgsolver", package)
    monkeypatch.setitem(sys.modules, "tgsolver.mcp_client", module)


def sandbox(folder: Path, scripts: list[str]) -> Path:
    """Copy the scripts, posts.md and stub images into a folder the scripts treat as the root."""
    folder.mkdir(parents=True, exist_ok=True)
    for name in scripts:
        shutil.copy(ROOT / "src/tezfan/modules/publishing" / name, folder / name)
    shutil.copy(ROOT / "posts.md", folder / "posts.md")
    out = folder / "out"
    (out / "slayd").mkdir(parents=True)
    for n in ("oddiy_1", "oddiy_2", "yaxshi_1", "yaxshi_2", "pro_1", "pro_2"):
        (out / f"rezyume_{n}.png").write_bytes(b"png")
    for n in ("banner_1_yechim", "banner_2_narxlar", "banner_3_kafolat"):
        (out / f"{n}.png").write_bytes(b"png")
    for i in range(1, 9):
        (out / "slayd" / f"slayd_{i}.png").write_bytes(b"png")
    return folder


def run_script(script: Path) -> None:
    runpy.run_path(str(script), run_name="characterization")


def compare_or_record(
    name: str, calls: list[tuple[str, dict[str, Any]]], replace: dict[str, str]
) -> None:
    record = [{"tool": tool, "args": normalise(args, replace)} for tool, args in calls]
    path = GOLDEN / f"{name}.json"
    if os.environ.get("UPDATE_GOLDEN") == "1" or not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
        return
    expected = json.loads(path.read_text(encoding="utf-8"))
    assert record == expected, name


def normalise(value: Any, replace: dict[str, str]) -> Any:
    """Replace per-run folder names (temporary paths) so the golden is stable."""
    if isinstance(value, str):
        for real, token in replace.items():
            value = value.replace(real, token)
        return value
    if isinstance(value, list):
        return [normalise(item, replace) for item in value]
    if isinstance(value, dict):
        return {key: normalise(item, replace) for key, item in value.items()}
    return value
