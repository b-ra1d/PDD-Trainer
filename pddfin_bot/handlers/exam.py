import json
import os
import random
from datetime import datetime

from aiogram import Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery

from utils.states import ExamState
from utils.keyboards import build_answers_kb
from database.db import add_user, save_exam_result, add_mistake, clear_mistakes

router = Router()

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUESTIONS_PATH = os.path.join(BASE_DIR, "data", "questions.json")


def load_questions() -> list[dict]:
    with open(QUESTIONS_PATH, "r", encoding="utf-8-sig") as f:
        return json.load(f)


@router.message(Command("exam"))
async def cmd_exam(message: Message, state: FSMContext) -> None:
    await add_user(message.from_user.id, message.from_user.full_name)
    questions = load_questions()
    random.shuffle(questions)
    questions = questions[:20]

    await state.set_state(ExamState.in_exam)
    await state.update_data(
        user_id=message.from_user.id,
        questions=questions,
        index=0,
        correct=0,
        wrong=0,
        started_at=datetime.utcnow().isoformat(),
        mistakes=[]
    )

    await send_question(message, state)


async def send_question(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    idx = data["index"]
    questions = data["questions"]

    if idx >= len(questions):
        await finish_exam(message, state)
        return

    q = questions[idx]
    text = f"Вопрос {idx + 1}/20:\n{q['question']}"
    kb = build_answers_kb(q["options"])
    await message.answer(text, reply_markup=kb)


@router.callback_query(ExamState.in_exam)
async def handle_answer(call: CallbackQuery, state: FSMContext) -> None:
    data = await state.get_data()
    idx = data["index"]
    questions = data["questions"]

    q = questions[idx]
    answer = call.data

    correct = data["correct"]
    wrong = data["wrong"]
    mistakes = data["mistakes"]

    if answer == q["correct"]:
        correct += 1
        await call.answer("Верно!")
    else:
        wrong += 1
        mistakes.append(q)
        await add_mistake(call.from_user.id, q["question"], q["correct"])
        await call.answer("Неверно")

    idx += 1
    await state.update_data(index=idx, correct=correct, wrong=wrong, mistakes=mistakes)

    if wrong > 2:
        await finish_exam(call.message, state, forced_fail=True)
        return

    await send_question(call.message, state)


async def finish_exam(message: Message, state: FSMContext, forced_fail: bool = False) -> None:
    data = await state.get_data()
    correct = data["correct"]
    wrong = data["wrong"]
    user_id = data.get("user_id", message.chat.id)

    await save_exam_result(user_id=user_id, score=correct, total=20)

    status = "СДАЛ" if wrong <= 2 and not forced_fail else "НЕ СДАЛ"
    await message.answer(f"Экзамен завершен. Правильных: {correct}, ошибок: {wrong}. {status}")

    if not forced_fail:
        await clear_mistakes(user_id)

    await state.clear()
