"""Render the TezFan sample deck (1280x720) with headless Chrome, one PNG per slide plus a joined PDF."""

import subprocess
import time
from typing import Any

from PIL import Image, JpegImagePlugin, PdfImagePlugin  # noqa: F401  (the PDF writer needs both registered)

from tezfan.infrastructure.paths import project_root

ROOT = project_root()
OUT = ROOT / "out" / "slayd"
SRC = ROOT / "html" / "slayd"
OUT.mkdir(parents=True, exist_ok=True)
SRC.mkdir(parents=True, exist_ok=True)
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
NAVY, NAVY2, GOLD, INK, MUTED, PALE = (
    "#1c2458",
    "#12163a",
    "#f5a800",
    "#1b2140",
    "#5b6280",
    "#f3f4fb",
)
CSS = f"""*{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:'Segoe UI',sans-serif;color:{INK}}}
.s{{width:1280px;height:720px;background:#fff;position:relative;overflow:hidden;padding:56px 72px 64px}}
.bar{{position:absolute;left:0;top:0;width:14px;height:100%;background:{NAVY}}}
h1{{font-size:46px;font-weight:800;color:{NAVY};letter-spacing:-.5px}}
.u{{width:84px;height:6px;background:{GOLD};border-radius:3px;margin:14px 0 30px}}
.f{{position:absolute;left:72px;right:48px;bottom:22px;display:flex;justify-content:space-between;font-size:17px;color:{MUTED}}}
.t{{font-size:28px;line-height:1.45}}
.box{{background:{PALE};border-radius:18px;padding:26px 32px}}
.fm{{font-family:'Cambria Math','Cambria',serif;font-size:44px;font-weight:600;color:{NAVY};text-align:center}}
b.g{{color:#b87900}}
sub,sup{{font-size:.65em}}"""


def page(n: Any, title: Any, body: Any) -> Any:
    return f"""<div class=s><div class=bar></div><h1>{title}</h1><div class=u></div>{body}
<div class=f><span>Kimyoviy reaksiya tezligi</span><span>NAMUNA · TezFan · {n}/8</span></div></div>"""


def card(head: Any, text: Any) -> Any:
    return f"<div class=box style='padding:20px 24px'><div style='font-size:27px;font-weight:700;color:{NAVY};margin-bottom:6px'>{head}</div><div style='font-size:23px;line-height:1.35'>{text}</div></div>"


TITLE = f"""<div class=s style="background:linear-gradient(150deg,{NAVY},{NAVY2});color:#fff;padding:90px">
<div style="position:absolute;right:-120px;top:-120px;width:500px;height:500px;border-radius:50%;background:{GOLD};opacity:.14"></div>
<div style="font-size:26px;letter-spacing:3px;color:{GOLD};font-weight:700">KIMYO · TAQDIMOT</div>
<div style="font-size:84px;font-weight:800;line-height:1.08;margin-top:34px">Kimyoviy reaksiya<br>tezligi</div>
<div style="width:110px;height:7px;background:{GOLD};border-radius:4px;margin:36px 0"></div>
<div style="font-size:32px;opacity:.92">Ta'rifi, omillar, qonunlar va masala</div>
<div style="position:absolute;left:90px;bottom:54px;font-size:22px;opacity:.75">Tayyorladi: [Ism, guruh]</div>
<div style="position:absolute;right:60px;bottom:54px;font-size:20px;opacity:.75">NAMUNA · TezFan · 1/8</div></div>"""

DEF = page(
    2,
    "Reaksiya tezligi nima?",
    f"""
<div class=t>Vaqt birligida reaksiyaga kirishuvchi yoki hosil bo'luvchi modda konsentratsiyasining o'zgarishi.</div>
<div class=box style="margin:26px 0"><div class=fm>v = ΔC / Δt</div>
<div style="text-align:center;font-size:24px;color:{MUTED};margin-top:8px">ΔC: konsentratsiya o'zgarishi (mol/L), Δt: vaqt (s). Birligi: mol/(L·s)</div></div>
<div class=t><b>Misol.</b> Modda konsentratsiyasi 20 sekundda 1,0 dan 0,6 mol/L gacha kamaydi:</div>
<div class=fm style="font-size:36px;margin-top:12px">v = (1,0 − 0,6) / 20 = <span style="color:#b87900">0,02 mol/(L·s)</span></div>""",
)

FACT = page(
    3,
    "Tezlikka nimalar ta'sir qiladi?",
    f"""<div style="display:grid;grid-template-columns:1fr 1fr;gap:18px">
{card("Moddalar tabiati", "Faol metallar kislota bilan tezroq reaksiyaga kirishadi.")}
{card("Konsentratsiya", "Konsentratsiya oshsa, to'qnashuvlar soni ortadi.")}
{card("Harorat", "Harorat oshsa, faol molekulalar ulushi ortadi.")}
{card("Katalizator", "Faollanish energiyasini kamaytiradi, o'zi sarflanmaydi.")}
{card("Sirt yuzasi", "Qattiq modda maydalansa, reaksiya tezlashadi.")}
{card("Bosim", "Gazlarda bosim oshsa, konsentratsiya ham oshadi.")}</div>""",
)

MASS = page(
    4,
    "Massalar ta'siri qonuni",
    f"""
<div class=t>Elementar reaksiyada tezlik moddalar konsentratsiyalari ko'paytmasiga, ularning koeffitsiyentlari darajasida, to'g'ri proporsional.</div>
<div class=box style="margin:24px 0"><div class=fm style="font-size:38px">2NO + O<sub>2</sub> → 2NO<sub>2</sub></div>
<div class=fm style="margin-top:10px">v = k · [NO]<sup>2</sup> · [O<sub>2</sub>]</div></div>
<div class=t><b>Natija.</b> [NO] 2 marta oshirilsa, tezlik 2<sup>2</sup> = <b class=g>4 marta</b> ortadi. [O<sub>2</sub>] 2 marta oshirilsa, tezlik <b class=g>2 marta</b> ortadi.</div>
<div style="font-size:23px;color:{MUTED};margin-top:12px">k: tezlik konstantasi. Qattiq moddalar ifodaga yozilmaydi.</div>""",
)

VALS = [(20, 1), (30, 2), (40, 4), (50, 8)]
bars = "".join(
    f"""<g><rect x="{60 + i * 112}" y="{330 - v * 35}" width="74" height="{v * 35}" rx="6" fill="{GOLD if v == 8 else NAVY}"/>
<text x="{97 + i * 112}" y="{318 - v * 35}" text-anchor="middle" font-size="27" font-weight="700" fill="{INK}">{v}×</text>
<text x="{97 + i * 112}" y="364" text-anchor="middle" font-size="24" fill="{MUTED}">{t} °C</text></g>"""
    for i, (t, v) in enumerate(VALS)
)
TEMP = page(
    5,
    "Harorat: Vant-Goff qoidasi",
    f"""<div style="display:flex;gap:30px;align-items:flex-start"><div style="flex:1">
<div class=t>Harorat har 10 °C ga oshganda tezlik odatda 2–4 marta ortadi.</div>
<div class=box style="margin:24px 0;padding:24px 18px"><div class=fm style="font-size:40px">v<sub>2</sub> = v<sub>1</sub> · γ<sup>(t₂ − t₁)/10</sup></div></div>
<div class=t>γ: harorat koeffitsiyenti. Grafikda γ = 2: 30 °C o'sishda tezlik 2<sup>3</sup> = <b class=g>8 marta</b> ortadi.</div></div>
<svg width="540" height="400" viewBox="0 0 540 400" font-family="Segoe UI"><line x1="40" y1="330" x2="520" y2="330" stroke="{MUTED}" stroke-width="2"/>{bars}</svg></div>""",
)

ENERGY = page(
    6,
    "Katalizator qanday ishlaydi?",
    f"""<div style="display:flex;gap:26px;align-items:center">
<svg width="660" height="440" viewBox="0 0 660 440" font-family="Segoe UI">
<line x1="60" y1="20" x2="60" y2="390" stroke="{MUTED}" stroke-width="2"/><line x1="60" y1="390" x2="640" y2="390" stroke="{MUTED}" stroke-width="2"/>
<text transform="translate(28 250) rotate(-90)" font-size="22" fill="{MUTED}">Energiya</text><text x="350" y="426" text-anchor="middle" font-size="22" fill="{MUTED}">Reaksiya borishi</text>
<path d="M70 260 H170 C260 260 260 60 340 60 C420 60 420 330 510 330 H630" fill="none" stroke="{NAVY}" stroke-width="5"/>
<path d="M170 260 C260 260 270 170 340 170 C410 170 420 330 510 330" fill="none" stroke="{GOLD}" stroke-width="5" stroke-dasharray="12 8"/>
<text x="128" y="248" text-anchor="middle" font-size="21" fill="{INK}">Boshlang'ich</text><text x="570" y="318" text-anchor="middle" font-size="21" fill="{INK}">Mahsulot</text>
<line x1="440" y1="44" x2="486" y2="44" stroke="{NAVY}" stroke-width="5"/><text x="496" y="52" font-size="21" font-weight="700" fill="{NAVY}">katalizatorsiz</text>
<line x1="440" y1="84" x2="486" y2="84" stroke="{GOLD}" stroke-width="5" stroke-dasharray="12 8"/><text x="496" y="92" font-size="21" font-weight="700" fill="#b87900">katalizator bilan</text></svg>
<div style="flex:1"><div class=t>Katalizator reaksiyani <b>kichikroq energiya to'sig'i</b> orqali olib boradi.</div>
<div class=t style="margin-top:20px">Reaksiya issiqligi <b>o'zgarmaydi</b>, katalizator sarflanmaydi.</div>
<div class=box style="margin-top:24px;font-size:24px;line-height:1.4"><b>Misol:</b> 2H<sub>2</sub>O<sub>2</sub> → 2H<sub>2</sub>O + O<sub>2</sub> reaksiyasi MnO<sub>2</sub> ishtirokida keskin tezlashadi.</div></div></div>""",
)

TASK = page(
    7,
    "Masala yechimi",
    f"""
<div class=box style="font-size:27px;line-height:1.4"><b>Shart.</b> Reaksiya 20 °C da 16 daqiqada tugaydi. γ = 2 bo'lsa, u 50 °C da necha daqiqada tugaydi?</div>
<div style="margin-top:26px;font-size:28px;line-height:1.75"><b class=g>1.</b> Harorat farqi: 50 − 20 = 30 °C<br>
<b class=g>2.</b> Tezlik necha marta ortadi: 2<sup>30/10</sup> = 2<sup>3</sup> = 8<br>
<b class=g>3.</b> Tezlik 8 marta ortsa, vaqt 8 marta kamayadi: 16 : 8 = 2</div>
<div style="margin-top:22px;background:{NAVY};color:#fff;border-radius:14px;padding:16px 30px;font-size:32px;font-weight:700;display:inline-block">Javob: 2 daqiqa</div>""",
)

END = page(
    8,
    "Xulosa",
    f"""<div style="display:grid;grid-template-columns:1fr 1fr;gap:34px">
<div class=t style="font-size:26px"><div style="font-weight:700;color:{NAVY};margin-bottom:12px">Asosiy fikrlar</div>
✓ Tezlik: v = ΔC / Δt<br>✓ Konsentratsiya: massalar ta'siri qonuni<br>✓ Harorat: Vant-Goff qoidasi<br>✓ Katalizator energiya to'sig'ini pasaytiradi</div>
<div class=box style="font-size:26px;line-height:1.5"><div style="font-weight:700;color:{NAVY};margin-bottom:12px">Hayotda</div>
Oziq-ovqat muzlatgichda sekinroq buziladi: harorat past.<br>Maydalangan dori tezroq eriydi: sirt yuzasi katta.</div></div>
<div style="text-align:center;font-size:34px;font-weight:700;color:{NAVY};margin-top:56px">E'tiboringiz uchun rahmat!</div>""",
)

slides = [TITLE, DEF, FACT, MASS, TEMP, ENERGY, TASK, END]
for i, body in enumerate(slides, 1):
    p = SRC / f"{i}.html"
    p.write_text(f"<!doctype html><meta charset=utf-8><style>{CSS}</style>{body}", encoding="utf-8")
    png = OUT / f"slayd_{i}.png"
    png.unlink(missing_ok=True)
    subprocess.run(
        [
            CHROME,
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            "--force-device-scale-factor=1",
            "--window-size=1280,720",
            f"--screenshot={png}",
            p.as_uri(),
        ],
        capture_output=True,
        timeout=120,
    )
    for _ in range(40):
        if png.exists() and png.stat().st_size > 2000:
            break
        time.sleep(0.5)
time.sleep(1)
imgs = [Image.open(OUT / f"slayd_{i}.png").convert("RGB") for i in range(1, 9)]
print({im.size for im in imgs})
imgs[0].save(OUT / "slayd_namuna.pdf", save_all=True, append_images=imgs[1:], resolution=96)
sheet = Image.new("RGB", (1290, 1460), "#777")
for i, im in enumerate(imgs):
    sheet.paste(im.resize((640, 360)), ((i % 2) * 650, (i // 2) * 366))
sheet.save(ROOT / "sheet_slayd.png")
