"""Bot handlers: /start only. No ordering or payment logic lives here."""

from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message

from tezfan.i18n import t

router = Router(name="tezfan")

GREETING = t("greeting")


@router.message(CommandStart())
async def cmd_start(message: Message) -> None:
    lang = (message.from_user.language_code if message.from_user else None) or "uz"
    await message.answer(t("greeting", lang))
