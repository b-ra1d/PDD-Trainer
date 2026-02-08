from aiogram import Router
from aiogram.filters import CommandStart, Command
from aiogram.types import Message

from database.db import add_user
from utils.keyboards import main_menu_kb

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message) -> None:
    user_id = message.from_user.id
    name = message.from_user.full_name
    await add_user(user_id, name)
    await message.answer(
        "Привет! Я PDD Trainer.\n"
        "Команды: /exam, /exam_mistakes, /cabinet, /help",
        reply_markup=main_menu_kb(),
    )


@router.message(Command("help"))
async def cmd_help(message: Message) -> None:
    await message.answer(
        "Доступные команды:\n"
        "/start — регистрация\n"
        "/exam — экзамен ПДД\n"
        "/exam_mistakes — экзамен по ошибкам\n"
        "/cabinet — личный кабинет\n"
        "/help — помощь",
        reply_markup=main_menu_kb(),
    )

