"""Heartbeat loop, Sentry init, probe server and the bot's startup path, without network access."""

import asyncio
from typing import Any, ClassVar

import aiohttp
import pytest
import sentry_sdk

from tezfan.infrastructure.observability import errors, heartbeat, probes
from tezfan.runtime import main as bot_main

KEY = "test-ping-key"


class OkResponse:
    async def __aenter__(self) -> OkResponse:
        return self

    async def __aexit__(self, *_: object) -> None:
        return None

    def raise_for_status(self) -> None:
        return None


class FailingGet:
    async def __aenter__(self) -> None:
        raise aiohttp.ClientConnectionError("offline")

    async def __aexit__(self, *_: object) -> None:
        return None


class RecordingSession:
    urls: ClassVar[list[str]] = []
    fail = False

    def __init__(self, *_: object, **__: object) -> None:
        RecordingSession.urls = []

    async def __aenter__(self) -> RecordingSession:
        return self

    async def __aexit__(self, *_: object) -> None:
        return None

    def get(self, url: str) -> Any:
        RecordingSession.urls.append(url)
        return FailingGet() if RecordingSession.fail else OkResponse()


def test_heartbeat_pings_start_then_beats_while_running(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("HC_PING_KEY", KEY)
    monkeypatch.setattr(heartbeat, "INTERVAL", 0)
    monkeypatch.setattr(aiohttp, "ClientSession", RecordingSession)

    async def ready() -> bool:
        return False

    async def body() -> None:
        async with heartbeat.heartbeat(ready):
            await asyncio.sleep(0.01)

    asyncio.run(body())
    assert RecordingSession.urls[0] == f"https://hc-ping.com/{KEY}/tezfan-bot/start?create=1"
    assert f"https://hc-ping.com/{KEY}/tezfan-bot/fail?create=1" in RecordingSession.urls


def test_a_failed_ping_is_logged_not_raised(monkeypatch: pytest.MonkeyPatch) -> None:
    RecordingSession.fail = True
    session = RecordingSession()
    try:
        asyncio.run(heartbeat.ping(session, KEY))  # type: ignore[arg-type]  # fake session
    finally:
        RecordingSession.fail = False
    assert RecordingSession.urls == [f"https://hc-ping.com/{KEY}/tezfan-bot?create=1"]


def test_sentry_starts_with_the_scrubbing_hook(monkeypatch: pytest.MonkeyPatch) -> None:
    seen: dict[str, Any] = {}
    monkeypatch.setenv("SENTRY_DSN", "https://key@example.invalid/1")
    monkeypatch.setattr(sentry_sdk, "init", lambda **kwargs: seen.update(kwargs))
    errors.start_error_reporting()
    assert seen["dsn"] == "https://key@example.invalid/1"
    assert seen["before_send"] is errors.scrub


def test_probe_server_starts_and_stops_on_its_port(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TEZFAN_PROBE_PORT", "0")

    async def body() -> None:
        runner = await probes.serve_probes()
        await runner.cleanup()

    asyncio.run(body())


class FakeBot:
    def __init__(self, token: str) -> None:
        self.token = token

    async def get_me(self) -> object:
        return object()


class FakeObserver:
    def middleware(self, middleware: object) -> None:
        return None

    outer_middleware = middleware


class FakeDispatcher:
    polled: ClassVar[list[object]] = []

    def __init__(self) -> None:
        self.update = FakeObserver()
        self.message = FakeObserver()

    def include_router(self, router: object) -> None:
        return None

    async def start_polling(self, bot: object) -> None:
        FakeDispatcher.polled.append(bot)


def test_main_starts_probes_watch_and_polling(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("BOT_TOKEN", "123:TOKEN")
    monkeypatch.setenv("TEZFAN_PROBE_PORT", "0")
    monkeypatch.delenv("HC_PING_KEY", raising=False)
    monkeypatch.delenv("SENTRY_DSN", raising=False)
    monkeypatch.setattr(bot_main, "Bot", FakeBot)
    monkeypatch.setattr(bot_main, "Dispatcher", FakeDispatcher)
    FakeDispatcher.polled = []
    asyncio.run(bot_main.main())
    assert len(FakeDispatcher.polled) == 1
