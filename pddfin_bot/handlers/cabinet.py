from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from database.db import add_user, get_user_stats

router = Router()


@router.message(Command("cabinet"))
async def cabinet_handler(message: Message) -> None:
    user_id = message.from_user.id
    await add_user(user_id, message.from_user.full_name)

    total_attempts, passed, failed, best_score, avg_score, pass_percent = await get_user_stats(user_id)

    text = (
        "Личный кабинет:\n"
        f"User ID: {user_id}\n"
        f"Всего попыток: {total_attempts}\n"
        f"Сдано: {passed}\n"
        f"Не сдано: {failed}\n"
        f"Лучший результат: {best_score}/20\n"
        f"Средний балл: {avg_score}\n"
        f"Процент сдачи: {pass_percent}%"
    )
    await message.answer(text)
