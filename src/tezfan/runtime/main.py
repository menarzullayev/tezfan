"""Start the bot with long polling. BOT_TOKEN comes from the environment, never from the code."""

import asyncio
import os

from aiogram import Bot, Dispatcher

from tezfan.presentation.bot.handlers import router


async def main() -> None:
    token = os.environ["BOT_TOKEN"]
    bot = Bot(token)
    dispatcher = Dispatcher()
    dispatcher.include_router(router)
    await dispatcher.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
