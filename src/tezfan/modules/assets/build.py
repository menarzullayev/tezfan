"""Render the TezFan banners and sample resumes from HTML with headless Chrome. All resume data is invented."""

import html
import shutil
import subprocess
from pathlib import Path
from typing import Any

from tezfan.infrastructure.paths import project_root

ROOT = project_root()
OUT = ROOT / "out"
SRC = ROOT / "html"
OUT.mkdir(exist_ok=True)
SRC.mkdir(exist_ok=True)
CHROME = next(
    p
    for p in (
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        shutil.which("chrome") or "",
    )
    if p and Path(p).exists()
)
NAVY, NAVY2, GOLD = "#1c2458", "#12163a", "#ffbe2e"
BASE = "*{box-sizing:border-box;margin:0;padding:0}body{font-family:'Segoe UI','Segoe UI Emoji',sans-serif}"


def shot(name: Any, body: Any, w: Any, h: Any, pdf: Any = False) -> None:
    page = SRC / f"{name}.html"
    page.write_text(
        f"<!doctype html><meta charset=utf-8><style>{BASE}@page{{size:{w}px {h}px;margin:0}}</style>{body}",
        encoding="utf-8",
    )
    url = page.as_uri()
    flags = [
        CHROME,
        "--headless=new",
        "--disable-gpu",
        "--hide-scrollbars",
        "--force-device-scale-factor=1",
    ]
    subprocess.run(
        flags + [f"--window-size={w},{h}", f"--screenshot={OUT / (name + '.png')}", url],
        check=True,
        capture_output=True,
        timeout=120,
    )
    if pdf:
        subprocess.run(
            flags + [f"--print-to-pdf={OUT / (name + '.pdf')}", "--no-pdf-header-footer", url],
            check=True,
            capture_output=True,
            timeout=120,
        )


def logo(size: Any) -> Any:
    return f"<span style='font-weight:800;font-size:{size}px;letter-spacing:-1px'><span style='color:#fff'>Tez</span><span style='color:{GOLD}'>Fan</span></span>"


def frame(inner: Any) -> Any:
    return f"""<div style="width:1080px;height:1080px;background:linear-gradient(160deg,{NAVY},{NAVY2});color:#fff;padding:72px;display:flex;flex-direction:column;position:relative;overflow:hidden">
<div style="position:absolute;right:-140px;top:-140px;width:460px;height:460px;border-radius:50%;background:{GOLD};opacity:.12"></div>
<div>{logo(64)}</div>{inner}
<div style="margin-top:auto;display:flex;justify-content:space-between;align-items:center;border-top:2px solid rgba(255,255,255,.2);padding-top:30px;font-size:34px">
<span>🔎 Telegram qidiruvida: <b style="color:{GOLD}">TezFan</b></span></div></div>"""


def chip(icon: Any, title: Any, price: Any) -> Any:
    return f"""<div style="background:rgba(255,255,255,.09);border-radius:22px;padding:26px 34px;display:flex;justify-content:space-between;align-items:center;font-size:38px;margin-bottom:18px">
<span>{icon} {title}</span><b style="color:{GOLD};white-space:nowrap">{price}</b></div>"""


def tick(text: Any) -> Any:
    return f"<div style='font-size:40px;margin-bottom:18px'>{text}</div>"


shot(
    "banner_1_yechim",
    frame(f"""
<div style="margin-top:70px;font-size:96px;font-weight:800;line-height:1.08">Masala qiyinmi? 🤯</div>
<div style="margin-top:28px;font-size:60px;font-weight:700;line-height:1.2;color:{GOLD}">Yechamiz va tushuntiramiz! 🧠</div>
<div style="margin-top:64px">{tick("⏰ Shu kunning o'zida tayyor")}{tick("📚 Deyarli barcha fanlar")}{tick("💳 To'lov ishdan keyin")}{tick("💰 <b style='color:" + GOLD + "'>10 000 so'mdan</b>")}</div>"""),
    1080,
    1080,
)
shot(
    "banner_2_narxlar",
    frame(f"""
<div style="margin-top:36px;font-size:76px;font-weight:800;line-height:1.1">Topshiriq ko'payib ketdimi? 😅</div>
<div style="margin-top:34px">{chip("📚", "Masala", "10 000 so'mdan")}{chip("🖥", "Slayd, varag'i", "1 500 so'mdan")}{chip("📄", "Rezyume", "25 000 atrofida")}</div>
<div style="margin-top:14px;font-size:34px;line-height:1.45">🤖 AI bilan tez ishlaymiz, javobni tekshiramiz<br>🛠 Xato chiqsa, bepul tuzatamiz</div>"""),
    1080,
    1080,
)
shot(
    "banner_3_kafolat",
    frame(f"""
<div style="margin-top:70px;font-size:88px;font-weight:800;line-height:1.1">Avval ish,<br><span style="color:{GOLD}">keyin to'lov!</span> 💳</div>
<div style="margin-top:60px">{tick("🧠 Yechim va tushuntirish")}{tick("🤖 AI bilan tez, javob tekshiriladi")}{tick("🛠 Xato chiqsa, bepul tuzatamiz")}{tick("💸 Tuzata olmasak, pulni qaytaramiz")}</div>"""),
    1080,
    1080,
)

PEOPLE: list[dict[str, Any]] = [
    dict(
        file="rezyume_oddiy_1",
        level="Oddiy",
        name="Aziza Namunova",
        role="Bo'lajak o'qituvchi",
        phone="+998 90 000 00 01",
        mail="aziza@example.com",
        city="Toshkent",
        color="#222222",
        about="Boshlang'ich ta'lim yo'nalishi talabasi. Bolalar bilan ishlashni yoqtiraman, amaliyotda dars o'tish tajribam bor.",
        exp=[
            (
                "Amaliyotchi o'qituvchi",
                "Namuna maktabi",
                "2025",
                ["2-sinfda dars o'tishda qatnashdim", "Dars ishlanmalarini tayyorladim"],
            )
        ],
        edu=[("Boshlang'ich ta'lim, bakalavr", "Namuna universiteti", "2023 – 2027")],
        skills=["Word va PowerPoint", "Dars rejalash", "Jamoada ishlash"],
        langs=["O'zbek: ona tili", "Rus: o'rta"],
    ),
    dict(
        file="rezyume_oddiy_2",
        level="Oddiy",
        name="Bekzod Misolov",
        role="Sotuv menejeri",
        phone="+998 90 000 00 02",
        mail="bekzod@example.com",
        city="Samarqand",
        color="#222222",
        about="Mijozlar bilan ishlash tajribasiga ega xodim. Muloyim muloqot va tartibli hisobot yuritaman.",
        exp=[
            (
                "Sotuvchi-maslahatchi",
                "Namuna savdo do'koni",
                "2024 – hozir",
                [
                    "Kuniga 30 tagacha mijozga xizmat ko'rsataman",
                    "Kassa va ombor hisobini yurityapman",
                ],
            )
        ],
        edu=[("Iqtisodiyot, bakalavr", "Namuna instituti", "2020 – 2024")],
        skills=["Excel", "Mijozlar bilan ishlash", "Kassa dasturlari"],
        langs=["O'zbek: ona tili", "Rus: yaxshi"],
    ),
    dict(
        file="rezyume_yaxshi_1",
        level="Yaxshi",
        name="Dilnoza Sinovova",
        role="Marketing bo'yicha mutaxassis",
        phone="+998 90 000 00 03",
        mail="dilnoza@example.com",
        city="Toshkent",
        color="#0f766e",
        about="SMM va kontent bo'yicha 2 yillik tajriba. Reklama natijalarini raqamlar bilan kuzatib, byudjetni samarali taqsimlayman.",
        exp=[
            (
                "SMM mutaxassisi",
                "Namuna agentligi",
                "2024 – hozir",
                [
                    "Instagram va Telegram sahifalarini boshqaraman",
                    "Reklama kampaniyalarini rejalab, hisobot tayyorlayman",
                ],
            ),
            (
                "Kontent yozuvchi",
                "Namuna media",
                "2023 – 2024",
                ["Oyiga 40 ta post tayyorladim", "Fotosurat va qisqa videolarni muvofiqlashtirdim"],
            ),
        ],
        edu=[("Marketing, bakalavr", "Namuna universiteti", "2019 – 2023")],
        skills=["Kontent reja", "Meta Ads", "Canva", "Google Sheets"],
        langs=["O'zbek: ona tili", "Rus: yaxshi", "Ingliz: B2"],
    ),
    dict(
        file="rezyume_yaxshi_2",
        level="Yaxshi",
        name="Sardor Andozov",
        role="Buxgalter",
        phone="+998 90 000 00 04",
        mail="sardor@example.com",
        city="Farg'ona",
        color="#1d4ed8",
        about="Birlamchi hujjatlar va soliq hisobotlari bilan ishlash tajribasi 3 yil. Aniqlik va muddatga rioya qilaman.",
        exp=[
            (
                "Buxgalter",
                "Namuna MCHJ",
                "2023 – hozir",
                [
                    "Oylik va choraklik hisobotlarni tayyorlayman",
                    "Birlamchi hujjatlar aylanishini yuritaman",
                ],
            ),
            (
                "Buxgalter yordamchisi",
                "Namuna servis",
                "2021 – 2023",
                [
                    "Hisob-fakturalar va dalolatnomalarni rasmiylashtirdim",
                    "Bank ko'chirmalarini taqqosladim",
                ],
            ),
        ],
        edu=[("Buxgalteriya hisobi, bakalavr", "Namuna instituti", "2017 – 2021")],
        skills=["1C", "Excel", "Soliq hisoboti", "Hujjat aylanishi"],
        langs=["O'zbek: ona tili", "Rus: yaxshi"],
    ),
    dict(
        file="rezyume_pro_1",
        level="Pro",
        name="Malika Karimova-Namuna",
        role="Product Manager",
        phone="+998 90 000 00 05",
        mail="malika@example.com",
        city="Toshkent",
        color=NAVY,
        about="Raqamli mahsulotlarni g'oyadan ishga tushirishgacha olib boraman. Foydalanuvchi tadqiqoti va ma'lumotga tayanib qaror qabul qilaman, muhandislar va dizaynerlar bilan yaqin ishlayman.",
        exp=[
            (
                "Product Manager",
                "Namuna Tech",
                "2023 – hozir",
                [
                    "To'lov funksiyasini ishga tushirish jamoasini boshqaraman",
                    "Foydalanuvchilar bilan muntazam intervyu va tahlil o'tkazaman",
                    "Yo'l xaritasi va ustuvorliklarni belgilayman",
                ],
            ),
            (
                "Biznes-tahlilchi",
                "Namuna Fintech",
                "2020 – 2023",
                [
                    "Talablarni yig'ib, texnik vazifalar yozdim",
                    "Hisobot panellarini sozlab, jamoaga o'rgatdim",
                ],
            ),
        ],
        edu=[
            ("Axborot tizimlari, magistr", "Namuna universiteti", "2018 – 2020"),
            ("Iqtisodiyot, bakalavr", "Namuna universiteti", "2014 – 2018"),
        ],
        skills=["Mahsulot strategiyasi", "A/B test", "SQL", "Figma", "Jira"],
        langs=["O'zbek: ona tili", "Rus: erkin", "Ingliz: C1"],
    ),
    dict(
        file="rezyume_pro_2",
        level="Pro",
        name="Timur Rahimov-Namuna",
        role="Backend dasturchi",
        phone="+998 90 000 00 06",
        mail="timur@example.com",
        city="Toshkent",
        color="#7c2d12",
        about="Yuqori yuklamali veb-xizmatlar quraman. Ishonchlilik, kuzatuv va toza arxitekturaga e'tibor beraman, yosh dasturchilarga ustozlik qilaman.",
        exp=[
            (
                "Senior Backend Developer",
                "Namuna Systems",
                "2022 – hozir",
                [
                    "Buyurtmalar xizmatini mikroservislarga ajratdim",
                    "Kuzatuv va ogohlantirish tizimini joriy qildim",
                    "3 nafar dasturchiga ustozlik qilaman",
                ],
            ),
            (
                "Backend Developer",
                "Namuna Soft",
                "2019 – 2022",
                [
                    "REST API va integratsiyalarni ishlab chiqdim",
                    "Ma'lumotlar bazasi so'rovlarini optimallashtirdim",
                ],
            ),
        ],
        edu=[("Dasturiy injiniring, bakalavr", "Namuna universiteti", "2015 – 2019")],
        skills=["Python", "Go", "PostgreSQL", "Redis", "Docker", "Kubernetes"],
        langs=["O'zbek: ona tili", "Rus: erkin", "Ingliz: B2"],
    ),
]
e = html.escape
MARK = "<div style='position:absolute;right:26px;bottom:18px;font-size:13px;color:#9ca3af'>NAMUNA · TezFan · ma'lumotlar to'qima</div>"


def jobs(p: Any, c: Any) -> Any:
    return "".join(
        f"<div style='margin-bottom:16px'><div style='display:flex;justify-content:space-between'><b style='font-size:17px'>{e(t)}</b><span style='color:#6b7280;font-size:14px'>{e(y)}</span></div><div style='color:{c};font-size:15px;margin-bottom:4px'>{e(o)}</div><ul style='padding-left:18px;font-size:15px;line-height:1.5'>{''.join('<li>' + e(x) + '</li>' for x in b)}</ul></div>"
        for t, o, y, b in p["exp"]
    )


def study(p: Any) -> Any:
    return "".join(
        f"<div style='margin-bottom:10px'><b style='font-size:15px'>{e(t)}</b><div style='font-size:14px;color:#6b7280'>{e(o)}, {e(y)}</div></div>"
        for t, o, y in p["edu"]
    )


def head(title: Any, c: Any) -> Any:
    return f"<div style='font-size:15px;font-weight:700;letter-spacing:1.5px;text-transform:uppercase;color:{c};margin:22px 0 10px'>{title}</div>"


def oddiy(p: Any) -> Any:
    c = p["color"]
    return f"""<div style="width:794px;height:1123px;background:#fff;color:#111;padding:60px;position:relative">
<div style="font-size:34px;font-weight:700">{e(p["name"])}</div><div style="font-size:18px;color:#444;margin-top:4px">{e(p["role"])}</div>
<div style="font-size:14px;color:#555;margin-top:8px;padding-bottom:12px;border-bottom:1px solid #999">{e(p["phone"])} · {e(p["mail"])} · {e(p["city"])}</div>
{head("Men haqimda", c)}<div style="font-size:15px;line-height:1.55">{e(p["about"])}</div>
{head("Tajriba", c)}{jobs(p, "#444")}{head("Ta'lim", c)}{study(p)}
{head("Ko'nikmalar", c)}<div style="font-size:15px">{e(", ".join(p["skills"]))}</div>{head("Tillar", c)}<div style="font-size:15px">{e(", ".join(p["langs"]))}</div>{MARK}</div>"""


def yaxshi(p: Any) -> Any:
    c = p["color"]
    tags = "".join(
        f"<span style='display:inline-block;background:{c}15;color:{c};border-radius:6px;padding:5px 11px;margin:0 6px 6px 0;font-size:14px'>{e(s)}</span>"
        for s in p["skills"]
    )
    return f"""<div style="width:794px;height:1123px;background:#fff;color:#111;position:relative">
<div style="background:{c};color:#fff;padding:44px 56px"><div style="font-size:38px;font-weight:700">{e(p["name"])}</div><div style="font-size:20px;opacity:.92;margin-top:4px">{e(p["role"])}</div>
<div style="font-size:14px;opacity:.9;margin-top:12px">{e(p["phone"])} · {e(p["mail"])} · {e(p["city"])}</div></div>
<div style="padding:18px 56px">{head("Men haqimda", c)}<div style="font-size:15px;line-height:1.6">{e(p["about"])}</div>
{head("Ish tajribasi", c)}{jobs(p, c)}{head("Ta'lim", c)}{study(p)}{head("Ko'nikmalar", c)}<div>{tags}</div>{head("Tillar", c)}<div style="font-size:15px">{e(" · ".join(p["langs"]))}</div></div>{MARK}</div>"""


def pro(p: Any) -> Any:
    c = p["color"]
    ini = "".join(w[0] for w in p["name"].split()[:2])
    bars = "".join(
        f"<div style='margin-bottom:9px;font-size:14px'>{e(s)}<div style='height:5px;background:rgba(255,255,255,.2);border-radius:3px;margin-top:4px'><div style='height:5px;width:{92 - i * 7}%;background:{GOLD};border-radius:3px'></div></div></div>"
        for i, s in enumerate(p["skills"])
    )

    def side(t: str) -> str:
        return f"<div style='font-size:13px;font-weight:700;letter-spacing:1.5px;text-transform:uppercase;color:{GOLD};margin:28px 0 12px'>{t}</div>"

    return f"""<div style="width:794px;height:1123px;display:flex;background:#fff;color:#111;position:relative">
<div style="width:262px;background:{c};color:#fff;padding:44px 26px">
<div style="width:112px;height:112px;border-radius:50%;background:{GOLD};color:{c};font-size:44px;font-weight:800;display:flex;align-items:center;justify-content:center;margin:0 auto">{e(ini)}</div>
{side("Aloqa")}<div style="font-size:14px;line-height:1.8;overflow-wrap:anywhere">{e(p["phone"])}<br>{e(p["mail"])}<br>{e(p["city"])}</div>
{side("Ko'nikmalar")}{bars}{side("Tillar")}<div style="font-size:14px;line-height:1.8">{"<br>".join(e(x) for x in p["langs"])}</div></div>
<div style="flex:1;padding:44px 38px"><div style="font-size:32px;font-weight:800;line-height:1.15;color:{c}">{e(p["name"])}</div><div style="font-size:19px;margin-top:6px;color:#374151">{e(p["role"])}</div>
{head("Profil", c)}<div style="font-size:15px;line-height:1.6">{e(p["about"])}</div>{head("Ish tajribasi", c)}{jobs(p, c)}{head("Ta'lim", c)}{study(p)}</div>{MARK}</div>"""


ZOOM: dict[str, float] = {"Oddiy": 1.3, "Yaxshi": 1.26, "Pro": 1.16}
for p in PEOPLE:
    z = ZOOM[p["level"]]
    inner = {"Oddiy": oddiy, "Yaxshi": yaxshi, "Pro": pro}[p["level"]](p)
    inner = inner.replace(
        "width:794px;height:1123px", f"width:{794 / z:.1f}px;height:{1123 / z:.1f}px;zoom:{z}", 1
    )
    shot(p["file"], inner, 794, 1123, pdf=True)
print("chrome", CHROME)
print(sorted(x.name for x in OUT.iterdir()))
