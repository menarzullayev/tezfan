"""The heartbeat loop runs without HC_PING_KEY (decision 0008.11c); the key only decides the pings."""
from typing import Any

import asyncio
from typing import Any

import pytest

from tezfan.infrastructure.observability import heartbeat

pytestmark = pytest.mark.asyncio


async def test_without_a_key_the_loop_keeps_checking_and_sends_nothing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("HC_PING_KEY", raising=False)
    monkeypatch.setattr(heartbeat, "INTERVAL", 0.001)
    checks: list[int] = []
    pings: list[str] = []

    async def ready() -> bool:
        checks.append(1)
        return True

    async def ping(*args: Any, **kwargs: Any) -> None:
        pings.append("ping")

    monkeypatch.setattr(heartbeat, "ping", ping)
    async with heartbeat.heartbeat(ready):
        await asyncio.sleep(0.05)

    assert len(checks) >= 2
    assert pings == []
