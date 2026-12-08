"""Post the sample deck to @TezFan once, from a folder the Telegram server may read, and confirm it arrived."""

import shutil
import sys
import time
from pathlib import Path

from tezfan.infrastructure.paths import project_root

sys.path.insert(0, r"E:\telegram\bots\tg-solver")
from tgsolver.mcp_client import McpClient  # type: ignore[import-not-found]  # sibling project, not installed here

CAPTION = "🖥 Slayd namunasi: Kimyoviy reaksiya tezligi! 8 varaq: formula, grafik va masala bilan ✨ Varag'i 1 500 so'mdan 👉 Buyurtma: @menarzullayev"
OUT = project_root() / "out" / "slayd"
DST = Path.home() / ".tg-solver" / "handwrite" / "tezfan"
DST.mkdir(parents=True, exist_ok=True)
files = [str(shutil.copy(OUT / f"slayd_{i}.png", DST / f"slayd_{i}.png")) for i in range(1, 9)]
c = McpClient("telegram-chigwell-menarzullayev")
recent = c.call("list_messages", {"chat_id": "TezFan", "limit": 30}, timeout=60)["results"]
assert not any("Slayd namunasi" in (m.get("text") or "") for m in recent), "already posted"
print(
    str(
        c.call(
            "send_album",
            {"chat_id": "TezFan", "file_paths": files, "caption": CAPTION},
            timeout=300,
        )
    )[:120]
)
time.sleep(3)
ms = sorted(
    c.call("list_messages", {"chat_id": "TezFan", "limit": 8}, timeout=60)["results"],
    key=lambda m: m["id"],
)
print([(m["id"], m.get("media"), (m.get("text") or "")[:24]) for m in ms])
print(
    "pinned:",
    [
        m["id"]
        for m in c.call("get_pinned_messages", {"chat_id": "TezFan"}, timeout=60).get("results", [])
    ]
    if True
    else "",
)
c.close()
