"""/health, /ready and /metrics on 127.0.0.1 for the bot process.

/ready is true while the last successful Telegram call is recent. The call is made by a
background loop (`watch_telegram`), never by a request, so probes stay cheap.
"""

import asyncio
import os
import time
from typing import Protocol

from aiohttp import web
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Gauge, generate_latest

from tezfan.infrastructure.observability.context_aiohttp import aiohttp_log_context

STALE_AFTER_S = 300.0
WATCH_INTERVAL_S = 60.0
TELEGRAM_CALL_TIMEOUT_S = 10.0  # a hung getMe is abandoned; the watch goes on
HOST = "127.0.0.1"

_last_ok: list[float] = [0.0]
TELEGRAM_OK = Counter("tezfan_telegram_ok_total", "Successful Telegram calls")
TELEGRAM_FAIL = Counter("tezfan_telegram_fail_total", "Failed Telegram calls")
LAST_OK_AGE = Gauge("tezfan_telegram_last_ok_age_seconds", "Seconds since the last good call")


class _Me(Protocol):
    async def get_me(self) -> object: ...


def mark_telegram_ok(now: float | None = None) -> None:
    _last_ok[0] = time.monotonic() if now is None else now
    TELEGRAM_OK.inc()


def ready(now: float | None = None) -> bool:
    current = time.monotonic() if now is None else now
    age = current - _last_ok[0]
    LAST_OK_AGE.set(age)
    return _last_ok[0] > 0 and age < STALE_AFTER_S


async def watch_telegram(bot: _Me, interval: float = WATCH_INTERVAL_S) -> None:
    while True:
        try:
            async with asyncio.timeout(TELEGRAM_CALL_TIMEOUT_S):
                await bot.get_me()
            mark_telegram_ok()
        except Exception:
            TELEGRAM_FAIL.inc()
        await asyncio.sleep(interval)


async def _health(_: web.Request) -> web.Response:
    return web.json_response({"status": "ok"})


async def _ready(_: web.Request) -> web.Response:
    ok = ready()
    return web.json_response({"ready": ok}, status=200 if ok else 503)


async def _metrics(_: web.Request) -> web.Response:
    return web.Response(body=generate_latest(), headers={"Content-Type": CONTENT_TYPE_LATEST})


def make_app() -> web.Application:
    app = web.Application(middlewares=[aiohttp_log_context])
    app.router.add_get("/health", _health)
    app.router.add_get("/ready", _ready)
    app.router.add_get("/metrics", _metrics)
    return app


def probe_port() -> int:
    # shortcut: fixed default, the deployment sets TEZFAN_PROBE_PORT
    return int(os.getenv("TEZFAN_PROBE_PORT", "8080"))


async def serve_probes() -> web.AppRunner:
    runner = web.AppRunner(make_app())
    await runner.setup()
    await web.TCPSite(runner, HOST, probe_port()).start()
    return runner
