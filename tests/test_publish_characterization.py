"""Characterization of the four publishing scripts: the recorded MCP calls are the golden.

Nothing is posted: the Telegram client is a recorder, sleeps are skipped, files live in a temp
folder. Set UPDATE_GOLDEN=1 to re-record after an intended change.
"""

from pathlib import Path

import pytest

from tests.publish_fakes import (
    RecordingClient,
    compare_or_record,
    install_fake_client,
    run_script,
    sandbox,
)


ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    fake_home = tmp_path / "home"
    fake_home.mkdir()
    monkeypatch.setenv("HOME", str(fake_home))
    monkeypatch.setenv("USERPROFILE", str(fake_home))
    monkeypatch.setattr("time.sleep", lambda _s: None)
    install_fake_client(monkeypatch)
    return fake_home


@pytest.mark.parametrize(
    "script",
    ["publish.py", "publish_album.py", "publish_banners.py", "publish_slides.py"],
)
def test_publish_script_calls_are_stable(
    script: str, tmp_path: Path, home: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    work = sandbox(tmp_path / "work", [script])
    monkeypatch.setenv("TEZFAN_ROOT", str(work))
    run_script(ROOT / "src/tezfan/modules/publishing" / script)
    replace = {str(work): "<SANDBOX>", str(home): "<HOME>"}
    compare_or_record(script.removesuffix(".py"), RecordingClient.calls, replace)
