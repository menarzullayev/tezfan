"""Bot handlers: /start only. No ordering or payment logic lives here."""

from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message

router = Router(name="tezfan")

GREETING = "Assalomu alaykum! TezFan botiga xush kelibsiz."


@router.message(CommandStart())
async def cmd_start(message: Message) -> None:
    await message.answer(GREETING)
