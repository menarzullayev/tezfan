"""The /start handler answers with the greeting, through a fake Telegram session (no network)."""

import asyncio
from datetime import UTC, datetime
from typing import Any

from aiogram import Bot, Dispatcher
from aiogram.client.session.base import BaseSession
from aiogram.methods import SendMessage, TelegramMethod
from aiogram.types import Chat, Message, Update, User

from tezfan.presentation.bot.handlers import GREETING, router

NOW = datetime(2026, 1, 1, tzinfo=UTC)


class FakeSession(BaseSession):
    def __init__(self) -> None:
        super().__init__()
        self.sent: list[str] = []

    async def close(self) -> None:
        return None

    async def make_request(
        self, bot: Bot, method: TelegramMethod[Any], timeout: int | None = None
    ) -> Any:
        assert isinstance(method, SendMessage)
        self.sent.append(method.text)
        return Message(message_id=1, date=NOW, chat=Chat(id=1, type="private"))

    async def stream_content(
        self,
        url: str,
        headers: dict[str, Any] | None = None,
        timeout: int = 30,
        chunk_size: int = 65536,
        raise_for_status: bool = True,
    ) -> Any:
        yield b""


def test_start_answers_with_the_greeting() -> None:
    session = FakeSession()
    bot = Bot("42:TEST", session=session)
    dispatcher = Dispatcher()
    dispatcher.include_router(router)
    message = Message(
        message_id=1,
        date=NOW,
        chat=Chat(id=7, type="private"),
        from_user=User(id=7, is_bot=False, first_name="x"),
        text="/start",
    )
    asyncio.run(dispatcher.feed_update(bot, Update(update_id=1, message=message)))
    assert session.sent == [GREETING]
