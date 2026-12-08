"""Start the bot: logs, error reporting, probes, Telegram watch, heartbeat and polling.

BOT_TOKEN comes from the environment, never from the code.
"""

import asyncio
import os

from aiogram import Bot, Dispatcher

from tezfan.infrastructure.observability.context_aiogram import HandlerLogContext, UpdateLogContext
from tezfan.infrastructure.observability.errors import start_error_reporting
from tezfan.infrastructure.observability.heartbeat import heartbeat
from tezfan.infrastructure.observability.logging import configure_logging
from tezfan.infrastructure.observability.probes import ready, serve_probes, watch_telegram
from tezfan.presentation.bot.handlers import router


async def main() -> None:
    configure_logging()
    start_error_reporting()
    bot = Bot(os.environ["BOT_TOKEN"])
    runner = await serve_probes()
    watcher = asyncio.create_task(watch_telegram(bot))
    dispatcher = Dispatcher()
    dispatcher.update.outer_middleware(UpdateLogContext())
    dispatcher.message.middleware(HandlerLogContext())
    dispatcher.include_router(router)
    try:
        async with heartbeat(lambda: asyncio.sleep(0, result=ready())):
            await dispatcher.start_polling(bot)
    finally:
        watcher.cancel()
        await runner.cleanup()


if __name__ == "__main__":
    asyncio.run(main())
