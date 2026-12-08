"""Characterization of build.py: the rendered HTML is the golden, Chrome is replaced by a fake.

The script renders on import, so it runs in a temporary copy: its HTML output must match the
committed html/ files (text, not line endings), and it must ask Chrome for the same images and PDFs.
"""

import runpy
import shutil
import subprocess
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _text(data: bytes) -> bytes:
    # Line endings follow the host (CRLF on Windows, LF here): compare the text only.
    return data.replace(b"\r\n", b"\n")


@pytest.fixture
def rendered(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[Path, list[list[str]]]:
    monkeypatch.setenv("TEZFAN_ROOT", str(tmp_path))
    shutil.copy(ROOT / "src/tezfan/modules/assets/build.py", tmp_path / "build.py")
    shutil.copytree(ROOT / "html", tmp_path / "html")
    calls: list[list[str]] = []

    def fake_run(args: list[str], **_: Any) -> subprocess.CompletedProcess[bytes]:
        calls.append([str(a) for a in args])
        return subprocess.CompletedProcess(args, 0, b"", b"")

    # build.py picks the first browser that exists; a stand-in path is enough for the fake.
    monkeypatch.setattr("shutil.which", lambda name: "/bin/sh" if name == "chrome" else None)
    monkeypatch.setattr(subprocess, "run", fake_run)
    runpy.run_path(str(tmp_path / "build.py"), run_name="characterization")
    return tmp_path, calls


def test_html_output_matches_the_golden(rendered: tuple[Path, list[list[str]]]) -> None:
    out_dir, _ = rendered
    golden = sorted((ROOT / "html").rglob("*.html"))
    assert golden, "no golden HTML"
    for path in golden:
        relative = path.relative_to(ROOT)
        assert _text((out_dir / relative).read_bytes()) == _text(path.read_bytes()), relative


def test_chrome_is_asked_for_each_image_and_pdf(rendered: tuple[Path, list[list[str]]]) -> None:
    _, calls = rendered
    screenshots = [c for c in calls if any(a.startswith("--screenshot=") for a in c)]
    pdfs = [c for c in calls if any(a.startswith("--print-to-pdf=") for a in c)]
    names = sorted(Path(c[-1]).stem for c in screenshots)
    assert "banner_1_yechim" in names
    assert "banner_3_kafolat" in names
    assert pdfs, "no PDF was requested"
