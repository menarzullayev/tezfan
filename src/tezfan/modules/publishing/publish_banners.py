"""Post the three banners to @TezFan once, from a folder the Telegram server may read, and confirm they arrived."""

import shutil
import sys
import time
from pathlib import Path

from tezfan.infrastructure.paths import project_root

sys.path.insert(0, r"E:\telegram\bots\tg-solver")
from tgsolver.mcp_client import McpClient  # type: ignore[import-not-found]  # sibling project, not installed here

CAPTION = "⚡️ Masalangizni yechamiz va tushuntiramiz! Shu kunning o'zida ⏰\n📚 10 000 so'mdan, to'lov ishdan keyin 💳\n👉 Buyurtma: @menarzullayev"
OUT = project_root() / "out"
DST = Path.home() / ".tg-solver" / "handwrite" / "tezfan"
DST.mkdir(parents=True, exist_ok=True)
files = [
    str(shutil.copy(OUT / f"{n}.png", DST / f"{n}.png"))
    for n in ("banner_1_yechim", "banner_2_narxlar", "banner_3_kafolat")
]
c = McpClient("telegram-chigwell-menarzullayev")
recent = c.call("list_messages", {"chat_id": "TezFan", "limit": 30}, timeout=60)["results"]
assert not any("Shu kunning o'zida ⏰\n📚 10 000" in (m.get("text") or "") for m in recent), (
    "already posted"
)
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
    c.call("list_messages", {"chat_id": "TezFan", "limit": 3}, timeout=60)["results"],
    key=lambda m: m["id"],
)
print([(m["id"], m.get("media"), (m.get("text") or "")[:26]) for m in ms])
print(
    "pinned:",
    [
        m["id"]
        for m in c.call("get_pinned_messages", {"chat_id": "TezFan"}, timeout=60).get("results", [])
    ],
)
c.close()
