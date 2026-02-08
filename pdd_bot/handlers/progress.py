import io
from datetime import datetime

import matplotlib.pyplot as plt
from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from database.db import get_progress

router = Router()


@router.message(Command("progress"))
async def cmd_progress(message: Message) -> None:
    data = await get_progress(message.from_user.id)
    if not data:
        await message.answer("Нет данных о прогрессе.")
        return

    dates = [d[0] for d in data]
    correct = [d[1] for d in data]
    wrong = [d[2] for d in data]

    plt.figure(figsize=(8, 4))
    plt.plot(dates, correct, label="Правильные")
    plt.plot(dates, wrong, label="Ошибки")
    plt.title("Прогресс")
    plt.xlabel("Дата")
    plt.ylabel("Количество")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.legend()

    buf = io.BytesIO()
    plt.savefig(buf, format="png")
    plt.close()
    buf.seek(0)

    await message.answer_photo(buf, caption="Ваш прогресс")
