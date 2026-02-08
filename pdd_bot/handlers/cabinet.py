from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from database.db import get_progress, add_user

router = Router()


@router.message(Command("cabinet"))
async def cmd_cabinet(message: Message) -> None:
    await add_user(message.from_user.id, message.from_user.full_name)
    rows = await get_progress(message.from_user.id)
    total = len(rows)
    passed = sum(1 for _, _, wrong in rows if int(wrong) <= 2)
    failed = sum(1 for _, _, wrong in rows if int(wrong) > 2)

    await message.answer(
        "Личный кабинет:\n"
        f"User ID: {message.from_user.id}\n"
        f"Всего попыток: {total}\n"
        f"Сдано: {passed}\n"
        f"Не сдано: {failed}"
    )
