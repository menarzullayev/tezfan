"""Healthchecks.io heartbeat for the bot: `/start` at startup, a ping while ready, `/fail` when not.

Every URL carries `?create=1` so the check exists after its first ping. Period 2 minutes and grace
3 minutes are set in the Healthchecks.io UI.
"""

import asyncio
import contextlib
import os
from collections.abc import AsyncIterator, Awaitable, Callable

import aiohttp
import structlog

log = structlog.get_logger(__name__)

SLUG = "tezfan-bot"
INTERVAL = 60.0


async def ping(session: aiohttp.ClientSession, key: str, signal: str = "") -> None:
    url = f"https://hc-ping.com/{key}/{SLUG}{signal}?create=1"
    try:
        async with session.get(url) as response:
            response.raise_for_status()
    except (aiohttp.ClientError, TimeoutError) as error:
        # The URL holds the ping key: log the error type only.
        log.warning("heartbeat_failed", error=type(error).__name__)


async def _beat(
    session: aiohttp.ClientSession, key: str, ready: Callable[[], Awaitable[bool]]
) -> None:
    while True:
        await asyncio.sleep(INTERVAL)
        await ping(session, key, "" if await ready() else "/fail")


async def _evaluate(ready: Callable[[], Awaitable[bool]]) -> None:
    """Without a key the loop still evaluates readiness each interval and sends nothing."""
    while True:
        await asyncio.sleep(INTERVAL)
        await ready()


@contextlib.asynccontextmanager
async def heartbeat(ready: Callable[[], Awaitable[bool]]) -> AsyncIterator[None]:
    """Run the loop while the block runs; HC_PING_KEY only decides whether pings are sent."""
    key = os.getenv("HC_PING_KEY") or None
    if not key:
        task = asyncio.create_task(_evaluate(ready))
        try:
            yield
        finally:
            task.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await task
        return
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=10)) as session:
        await ping(session, key, "/start")
        task = asyncio.create_task(_beat(session, key, ready))
        try:
            yield
        finally:
            task.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await task
