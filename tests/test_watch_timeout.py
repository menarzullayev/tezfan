"""The Telegram watch has a timeout: a hung getMe is abandoned and the watch keeps going."""

import asyncio

import pytest

from tezfan.infrastructure.observability import probes

pytestmark = pytest.mark.asyncio


async def test_a_hung_get_me_is_abandoned_and_the_watch_continues(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(probes, "TELEGRAM_CALL_TIMEOUT_S", 0.02)
    calls: list[int] = []

    class Bot:
        async def get_me(self) -> None:
            calls.append(1)
            await asyncio.sleep(3600)

    task = asyncio.create_task(probes.watch_telegram(Bot(), interval=0.001))
    await asyncio.sleep(0.2)
    task.cancel()

    assert len(calls) >= 3
