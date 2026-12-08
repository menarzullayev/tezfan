"""Characterization of slides.py: the slide HTML is the golden; Chrome is a fake image writer.

The script renders on import, so it runs in a temporary copy. Its HTML must match the committed
html/slayd/ golden (text, not line endings), and it must ask Chrome for eight 1280x720 screenshots.
"""

import runpy
import shutil
import subprocess
from pathlib import Path
from typing import Any

import pytest
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


def _text(data: bytes) -> bytes:
    return data.replace(b"\r\n", b"\n")


@pytest.fixture
def rendered(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[Path, list[list[str]]]:
    monkeypatch.setenv("TEZFAN_ROOT", str(tmp_path))
    shutil.copy(ROOT / "src/tezfan/modules/assets/slides.py", tmp_path / "slides.py")
    shutil.copytree(ROOT / "html", tmp_path / "html")
    calls: list[list[str]] = []

    def fake_run(args: list[str], **_: Any) -> subprocess.CompletedProcess[bytes]:
        calls.append([str(a) for a in args])
        shot = next((a for a in args if a.startswith("--screenshot=")), None)
        if shot is not None:
            Image.new("RGB", (1280, 720), "#1c2458").save(shot.split("=", 1)[1])
        return subprocess.CompletedProcess(args, 0, b"", b"")

    monkeypatch.setattr(subprocess, "run", fake_run)
    monkeypatch.setattr("time.sleep", lambda _s: None)
    runpy.run_path(str(tmp_path / "slides.py"), run_name="characterization")
    return tmp_path, calls


def test_slide_html_matches_the_golden(rendered: tuple[Path, list[list[str]]]) -> None:
    out_dir, _ = rendered
    golden = sorted((ROOT / "html" / "slayd").glob("*.html"))
    assert len(golden) == 8
    for path in golden:
        relative = path.relative_to(ROOT)
        assert _text((out_dir / relative).read_bytes()) == _text(path.read_bytes()), relative


def test_eight_screenshots_at_the_slide_size(rendered: tuple[Path, list[list[str]]]) -> None:
    _, calls = rendered
    shots = [c for c in calls if any(a.startswith("--screenshot=") for a in c)]
    assert len(shots) == 8
    assert all("--window-size=1280,720" in c for c in shots)
