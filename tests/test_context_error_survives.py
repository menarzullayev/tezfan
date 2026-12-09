"""The log context must survive an error: aiogram and aiohttp log it after the middleware returned.

Decision 0008.76, the same rule as docs/standards/logging.
"""

import asyncio

import pytest
from datetime import UTC, datetime
from typing import Any

import structlog
from aiogram import Bot, Dispatcher
from aiogram.types import Chat, ErrorEvent, Message, Update, User
from aiohttp import web
from aiohttp.test_utils import TestClient, TestServer

from tezfan.infrastructure.observability.context_aiogram import HandlerLogContext, UpdateLogContext
from tezfan.infrastructure.observability.context_aiohttp import aiohttp_log_context

pytestmark = pytest.mark.asyncio


async def test_aiogram_error_handler_still_sees_the_context() -> None:
    dp = Dispatcher()
    dp.update.outer_middleware(UpdateLogContext())
    dp.message.middleware(HandlerLogContext())
    seen: dict[int, dict[str, Any]] = {}

    async def fails(message: Message) -> None:
        await asyncio.sleep(0.001 * (message.message_id % 3))
        raise ValueError("boom")

    async def on_error(event: ErrorEvent) -> bool:
        seen[event.update.update_id] = dict(structlog.contextvars.get_contextvars())
        return True

    dp.message.register(fails)
    dp.errors.register(on_error)

    def update(n: int) -> Update:
        message = Message(
            message_id=n,
            date=datetime.now(UTC),
            chat=Chat(id=-n, type="private"),
            from_user=User(id=1000 + n, is_bot=False, first_name="A"),
            text="t",
        )
        return Update(update_id=n, message=message)

    # Built at run time so no token-shaped literal sits in the source.
    bot = Bot("123456:" + "A" * 35)
    await asyncio.gather(
        *(asyncio.create_task(dp.feed_update(bot, update(n))) for n in range(1, 31))
    )
    await bot.session.close()
    for n in range(1, 31):
        assert seen[n]["user_id"] == 1000 + n
        assert seen[n]["update_id"] == n
        assert "fails" in seen[n]["handler"]
    structlog.contextvars.clear_contextvars()


async def test_aiohttp_error_keeps_the_request_context() -> None:
    async def boom(request: web.Request) -> web.Response:
        raise web.HTTPInternalServerError(text="boom")

    seen: dict[str, Any] = {}

    async def spy(request: web.Request, handler: Any) -> web.StreamResponse:
        try:
            return await handler(request)
        finally:
            seen.update(structlog.contextvars.get_contextvars())

    app = web.Application(middlewares=[aiohttp_log_context, spy])
    app.router.add_get("/x", boom)
    async with TestClient(TestServer(app)) as client:
        response = await client.get("/x", headers={"X-Request-ID": "r1"})
        assert response.status == 500
    assert seen["request_id"] == "r1"
    structlog.contextvars.clear_contextvars()
