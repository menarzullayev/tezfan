"""Bot process: logs, probes, heartbeat URLs, error scrubbing and Fluent greetings."""

import asyncio
import json
import re
import time
from typing import Any

import aiohttp
import pytest
import sentry_sdk
import structlog
from aiohttp.test_utils import TestClient, TestServer

from tezfan.i18n import LOCALES, t
from tezfan.infrastructure.observability import errors, heartbeat, probes
from tezfan.infrastructure.observability import logging as logs

KEY = "test-ping-key"
REDACT_ME = "123456:ABCDEFGHIJKLMNOPQRSTUVWXYZabcdef1234"


class FakeResponse:
    async def __aenter__(self) -> FakeResponse:
        return self

    async def __aexit__(self, *_: object) -> None:
        return None

    def raise_for_status(self) -> None:
        return None


class FakeSession:
    def __init__(self) -> None:
        self.urls: list[str] = []

    def get(self, url: str) -> FakeResponse:
        self.urls.append(url)
        return FakeResponse()


@pytest.fixture(autouse=True)
def reset_probe_state() -> None:
    probes._last_ok[0] = 0.0


@pytest.mark.parametrize("signal", ["", "/start", "/fail"])
def test_every_ping_carries_create_1(signal: str) -> None:
    session = FakeSession()
    asyncio.run(heartbeat.ping(session, KEY, signal))  # type: ignore[arg-type]  # fake session
    assert session.urls == [f"https://hc-ping.com/{KEY}/tezfan-bot{signal}?create=1"]


def test_no_key_means_no_pings(monkeypatch: pytest.MonkeyPatch) -> None:
    def forbidden(*_: object, **__: object) -> None:
        raise AssertionError("no HTTP session without HC_PING_KEY")

    monkeypatch.delenv("HC_PING_KEY", raising=False)
    monkeypatch.setattr(aiohttp, "ClientSession", forbidden)

    async def ready() -> bool:
        return True

    async def body() -> str:
        async with heartbeat.heartbeat(ready):
            return "ran"

    assert asyncio.run(body()) == "ran"


def test_scrub_removes_extra_and_redacts_tokens() -> None:
    event: dict[str, Any] = {
        "logentry": {"message": f"bad token {REDACT_ME} for user 9"},
        "extra": {"uid": 9},
        "exception": {"values": [{"value": f"url https://api/bot{REDACT_ME}/getMe"}]},
    }
    cleaned = errors.scrub(event, {})  # type: ignore[arg-type]  # fake hint
    assert "extra" not in cleaned
    assert REDACT_ME not in str(cleaned)
    assert cleaned["logentry"] == {"message": "bad token [token] for user 9"}


def test_error_reporting_off_without_dsn(monkeypatch: pytest.MonkeyPatch) -> None:
    def forbidden(*_: object, **__: object) -> None:
        raise AssertionError("sentry must not start without SENTRY_DSN")

    monkeypatch.delenv("SENTRY_DSN", raising=False)
    monkeypatch.setattr(sentry_sdk, "init", forbidden)
    errors.start_error_reporting()


def test_logs_are_json_lines(capsys: pytest.CaptureFixture[str]) -> None:
    logs.configure_logging()
    structlog.get_logger("tezfan.test").info("probe_event", count=2)
    line = [ln for ln in capsys.readouterr().out.splitlines() if "probe_event" in ln][-1]
    record = json.loads(line)
    assert record["event"] == "probe_event"
    assert record["count"] == 2
    assert record["level"] == "info"


def test_ready_needs_a_recent_telegram_call() -> None:
    assert probes.ready(now=1000.0) is False
    probes.mark_telegram_ok(now=1000.0)
    assert probes.ready(now=1000.0 + 299) is True
    assert probes.ready(now=1000.0 + 301) is False


def test_probes_answer_on_health_ready_and_metrics() -> None:
    async def body() -> tuple[int, int, int, str]:
        async with TestClient(TestServer(probes.make_app())) as client:
            health = await client.get("/health")
            before = await client.get("/ready")
            probes.mark_telegram_ok()
            after = await client.get("/ready")
            metrics = await client.get("/metrics")
            return health.status, before.status, after.status, await metrics.text()

    health, before, after, metrics = asyncio.run(body())
    assert health == 200
    assert before == 503
    assert after == 200
    assert "tezfan_telegram_ok_total" in metrics


def test_probes_bind_to_localhost_and_take_the_port_from_the_environment(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    assert probes.HOST == "127.0.0.1"
    monkeypatch.setenv("TEZFAN_PROBE_PORT", "9911")
    assert probes.probe_port() == 9911


def test_watch_counts_failures_and_successes() -> None:
    class FlakyBot:
        def __init__(self) -> None:
            self.calls = 0

        async def get_me(self) -> object:
            self.calls += 1
            if self.calls == 1:
                raise ConnectionError("down")
            if self.calls == 3:
                raise asyncio.CancelledError
            return object()

    bot = FlakyBot()
    with pytest.raises(asyncio.CancelledError):
        asyncio.run(probes.watch_telegram(bot, interval=0))
    assert bot.calls == 3
    assert probes.ready(now=time.monotonic()) is True


@pytest.mark.parametrize("lang", LOCALES)
def test_greeting_renders_in_every_language(lang: str) -> None:
    assert t("greeting", lang)


def test_uz_greeting_is_the_original_text() -> None:
    assert t("greeting", "uz") == "Assalomu alaykum! TezFan botiga xush kelibsiz."


def test_unknown_language_falls_back_to_uz() -> None:
    assert t("greeting", "xx") == t("greeting", "uz")


def test_no_placeholders_leak_into_text() -> None:
    assert not re.search(r"\{|\}", t("greeting", "ru"))
