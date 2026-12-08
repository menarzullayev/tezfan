"""Publish the approved posts to @TezFan once. The catalog goes last and is pinned, so a visitor lands on it."""

import re
import sys
import time
from pathlib import Path
from typing import Any

from tezfan.infrastructure.paths import project_root

ROOT = project_root()
sys.path.insert(0, r"E:\telegram\bots\tg-solver")
from tgsolver.mcp_client import McpClient  # type: ignore[import-not-found]  # sibling project, not installed here

CH = "TezFan"
text = (ROOT / "posts.md").read_text(encoding="utf-8")
sections = re.split(r"^## (.+)$", text, flags=re.M)
parts = dict(zip(sections[1::2], sections[2::2]))


def clean(s: str) -> str:
    return s.split("### Optional")[0].strip()


about = clean(parts["Channel description"])
samples = [x.strip() for x in clean(parts["3. Samples"]).split("\n---\n")]
assert len(about) <= 255 and len(samples) == 2 and "Optional" not in clean(parts["5. FAQ"])
OUT = ROOT / "out"
resumes = [
    str(OUT / f"rezyume_{n}.png")
    for n in ("oddiy_1", "oddiy_2", "yaxshi_1", "yaxshi_2", "pro_1", "pro_2")
]
assert all(Path(p).exists() for p in resumes)
c = McpClient("telegram-chigwell-menarzullayev")
before = {
    m["id"] for m in c.call("list_messages", {"chat_id": CH, "limit": 20}, timeout=60)["results"]
}
assert not [
    m
    for m in c.call("list_messages", {"chat_id": CH, "limit": 20}, timeout=60)["results"]
    if (m.get("text") or "") not in ("", "[empty]")
], "channel already has posts"
print(
    "about",
    len(about),
    str(c.call("edit_chat_about", {"chat_id": CH, "about": about}, timeout=60))[:90],
)


def post(body: Any) -> None:
    print(
        str(c.call("send_message", {"chat_id": CH, "message": body}, timeout=60))[:70],
        "|",
        body[:34].replace("\n", " "),
        flush=True,
    )
    time.sleep(3)


for body in samples:
    post(body)
print(
    str(
        c.call(
            "send_album",
            {
                "chat_id": CH,
                "file_paths": resumes,
                "caption": "📄 Rezyume namunalari: Oddiy, Yaxshi va Pro! Ma'lumotlar to'qima. 25 000 so'm atrofida, darajasini tanlang 👀 Buyurtma: @menarzullayev",
            },
            timeout=300,
        )
    )[:90],
    flush=True,
)
time.sleep(3)
for key in ("2. Prices", "4. How to order", "5. FAQ", "1. Catalog (pinned)"):
    post(clean(parts[key]))
ms = sorted(
    c.call("list_messages", {"chat_id": CH, "limit": 30}, timeout=60)["results"],
    key=lambda m: m["id"],
)
catalog = next(
    m
    for m in reversed(ms)
    if "Masalangizni yechamiz" in (m.get("text") or "")
    and "Deyarli barcha" in (m.get("text") or "")
)
print(
    "pin", str(c.call("pin_message", {"chat_id": CH, "message_id": catalog["id"]}, timeout=60))[:90]
)
c.close()
