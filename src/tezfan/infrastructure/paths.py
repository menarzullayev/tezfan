"""Where the project files live: the folder the script is run from, or TEZFAN_ROOT."""

import os
from pathlib import Path


def project_root() -> Path:
    return Path(os.environ.get("TEZFAN_ROOT") or Path.cwd()).resolve()
