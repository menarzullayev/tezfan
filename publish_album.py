"""Send the resume samples to @TezFan from a folder the Telegram server may read; publish.py could not."""

import shutil
import sys
from pathlib import Path

sys.path.insert(0, r"E:\telegram\bots\tg-solver")
from tgsolver.mcp_client import McpClient

OUT = Path(__file__).resolve().parent / "out"
DST = Path.home() / ".tg-solver" / "handwrite" / "tezfan"
DST.mkdir(parents=True, exist_ok=True)
files = []
for n in ("oddiy_1", "oddiy_2", "yaxshi_1", "yaxshi_2", "pro_1", "pro_2"):
    files.append(str(shutil.copy(OUT / f"rezyume_{n}.png", DST / f"rezyume_{n}.png")))
c = McpClient("telegram-chigwell-menarzullayev")
res = str(
    c.call(
        "send_album",
        {
            "chat_id": "TezFan",
            "file_paths": files,
            "caption": "📄 Rezyume namunalari: Oddiy, Yaxshi va Pro! Ma'lumotlar to'qima. 25 000 so'm atrofida, darajasini tanlang 👀 Buyurtma: @menarzullayev",
        },
        timeout=300,
    )
)
print(res[:160])
c.close()
