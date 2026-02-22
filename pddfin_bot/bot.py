import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from config import BOT_TOKEN, DB_NAME
from handlers.start import router as start_router
from handlers.exam import router as exam_router
from handlers.exam_mistakes import router as exam_mistakes_router
from handlers.cabinet import router as cabinet_router
from database.db import init_db


async def main() -> None:
    logging.basicConfig(level=logging.INFO)
    logging.info("DB_NAME: %s", DB_NAME)
    await init_db()

    bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher()

    dp.include_router(start_router)
    dp.include_router(exam_router)
    dp.include_router(exam_mistakes_router)
    dp.include_router(cabinet_router)

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
