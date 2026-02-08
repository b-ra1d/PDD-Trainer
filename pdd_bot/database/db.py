import aiosqlite
from datetime import datetime

from config import DB_PATH


async def init_db() -> None:
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "CREATE TABLE IF NOT EXISTS users (user_id INTEGER PRIMARY KEY, name TEXT)"
        )
        await db.execute(
            "CREATE TABLE IF NOT EXISTS progress (user_id INTEGER, date TEXT, correct INTEGER, wrong INTEGER)"
        )
        await db.execute(
            "CREATE TABLE IF NOT EXISTS mistakes (user_id INTEGER, question TEXT, correct_answer TEXT)"
        )
        await db.commit()


async def add_user(user_id: int, name: str) -> None:
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT OR IGNORE INTO users (user_id, name) VALUES (?, ?)",
            (user_id, name),
        )
        await db.commit()


async def save_progress(user_id: int, correct: int, wrong: int) -> None:
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO progress (user_id, date, correct, wrong) VALUES (?, ?, ?, ?)",
            (user_id, datetime.utcnow().isoformat(), correct, wrong),
        )
        await db.commit()


async def add_mistake(user_id: int, question: str, correct_answer: str) -> None:
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO mistakes (user_id, question, correct_answer) VALUES (?, ?, ?)",
            (user_id, question, correct_answer),
        )
        await db.commit()


async def get_mistakes(user_id: int) -> list[str]:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT DISTINCT question FROM mistakes WHERE user_id = ?",
            (user_id,),
        ) as cursor:
            rows = await cursor.fetchall()
            return [r[0] for r in rows]


async def clear_mistakes(user_id: int) -> None:
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("DELETE FROM mistakes WHERE user_id = ?", (user_id,))
        await db.commit()


async def get_progress(user_id: int) -> list[tuple]:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT date, correct, wrong FROM progress WHERE user_id = ? ORDER BY date",
            (user_id,),
        ) as cursor:
            return await cursor.fetchall()


async def get_exam_stats(user_id: int) -> tuple[int, int, int]:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT COUNT(*), "
            "SUM(CASE WHEN wrong <= 2 THEN 1 ELSE 0 END), "
            "SUM(CASE WHEN wrong > 2 THEN 1 ELSE 0 END) "
            "FROM progress WHERE user_id = ?",
            (user_id,),
        ) as cursor:
            row = await cursor.fetchone()
            total = row[0] or 0
            passed = row[1] or 0
            failed = row[2] or 0
            return total, passed, failed
