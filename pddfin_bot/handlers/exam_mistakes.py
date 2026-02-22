import json
import os
import random

from aiogram import Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery

from utils.states import ExamMistakesState
from utils.keyboards import build_answers_kb
from database.db import add_user, get_mistakes, save_progress

router = Router()

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUESTIONS_PATH = os.path.join(BASE_DIR, "data", "questions.json")


def load_questions() -> list[dict]:
    with open(QUESTIONS_PATH, "r", encoding="utf-8-sig") as f:
        return json.load(f)


@router.message(Command("exam_mistakes"))
async def cmd_exam_mistakes(message: Message, state: FSMContext) -> None:
    await add_user(message.from_user.id, message.from_user.full_name)
    all_questions = load_questions()
    mistakes = await get_mistakes(message.from_user.id)

    mistake_questions = [q for q in all_questions if q["question"] in mistakes]

    if len(mistake_questions) < 20:
        remaining = [q for q in all_questions if q["question"] not in mistakes]
        random.shuffle(remaining)
        mistake_questions.extend(remaining[: 20 - len(mistake_questions)])

    random.shuffle(mistake_questions)
    mistake_questions = mistake_questions[:20]

    await state.set_state(ExamMistakesState.in_exam)
    await state.update_data(
        user_id=message.from_user.id,
        questions=mistake_questions,
        index=0,
        correct=0,
        wrong=0,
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
    text = f"Вопрос {idx + 1}/20 (по ошибкам):\n{q['question']}"
    kb = build_answers_kb(q["options"])
    await message.answer(text, reply_markup=kb)


@router.callback_query(ExamMistakesState.in_exam)
async def handle_answer(call: CallbackQuery, state: FSMContext) -> None:
    data = await state.get_data()
    idx = data["index"]
    questions = data["questions"]

    q = questions[idx]
    answer = call.data

    correct = data["correct"]
    wrong = data["wrong"]

    if answer == q["correct"]:
        correct += 1
        await call.answer("Верно!")
    else:
        wrong += 1
        await call.answer("Неверно")

    idx += 1
    await state.update_data(index=idx, correct=correct, wrong=wrong)

    if wrong > 2:
        await finish_exam(call.message, state, forced_fail=True)
        return

    await send_question(call.message, state)


async def finish_exam(message: Message, state: FSMContext, forced_fail: bool = False) -> None:
    data = await state.get_data()
    correct = data["correct"]
    wrong = data["wrong"]
    user_id = data.get("user_id", message.chat.id)

    await save_progress(user_id, correct, wrong)

    status = "СДАЛ" if wrong <= 2 and not forced_fail else "НЕ СДАЛ"
    await message.answer(
        f"Экзамен по ошибкам завершен. Правильных: {correct}, ошибок: {wrong}. {status}"
    )
    await state.clear()
