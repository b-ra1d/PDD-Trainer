import aiosqlite

from config import DB_NAME


async def init_db() -> None:
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "CREATE TABLE IF NOT EXISTS users ("
            "user_id INTEGER PRIMARY KEY, "
            "name TEXT"
            ")"
        )
        await db.execute(
            "CREATE TABLE IF NOT EXISTS exam_results ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, "
            "user_id INTEGER, "
            "score INTEGER, "
            "total INTEGER, "
            "passed INTEGER, "
            "date TIMESTAMP DEFAULT CURRENT_TIMESTAMP"
            ")"
        )
        await db.execute(
            "CREATE TABLE IF NOT EXISTS mistakes ("
            "user_id INTEGER, "
            "question TEXT, "
            "correct_answer TEXT"
            ")"
        )
        await db.commit()


async def add_user(user_id: int, name: str) -> None:
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "INSERT OR IGNORE INTO users (user_id, name) VALUES (?, ?)",
            (user_id, name),
        )
        await db.execute("UPDATE users SET name = ? WHERE user_id = ?", (name, user_id))
        await db.commit()


async def save_exam_result(user_id: int, score: int, total: int, passed_override: int | None = None) -> None:
    passed = 1 if score >= 18 else 0
    if passed_override is not None:
        passed = passed_override

    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "INSERT INTO exam_results (user_id, score, total, passed) VALUES (?, ?, ?, ?)",
            (user_id, score, total, passed),
        )
        await db.commit()


async def save_progress(user_id: int, correct: int, wrong: int) -> None:
    await save_exam_result(user_id=user_id, score=correct, total=20)


async def get_user_stats(user_id: int) -> tuple[int, int, int, int, float, float]:
    async with aiosqlite.connect(DB_NAME) as db:
        async with db.execute(
            "SELECT "
            "COUNT(*), "
            "COALESCE(SUM(passed), 0), "
            "COALESCE(MAX(score), 0), "
            "COALESCE(AVG(score), 0) "
            "FROM exam_results WHERE user_id = ?",
            (user_id,),
        ) as cursor:
            total_attempts, passed, best_score, avg_score = await cursor.fetchone()

    failed = (total_attempts or 0) - (passed or 0)
    pass_percent = ((passed or 0) / (total_attempts or 1) * 100) if (total_attempts or 0) > 0 else 0.0
    return total_attempts or 0, passed or 0, failed, best_score or 0, round(avg_score or 0.0, 1), round(pass_percent, 1)


async def add_mistake(user_id: int, question: str, correct_answer: str) -> None:
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "INSERT INTO mistakes (user_id, question, correct_answer) VALUES (?, ?, ?)",
            (user_id, question, correct_answer),
        )
        await db.commit()


async def get_mistakes(user_id: int) -> list[str]:
    async with aiosqlite.connect(DB_NAME) as db:
        async with db.execute(
            "SELECT DISTINCT question FROM mistakes WHERE user_id = ?",
            (user_id,),
        ) as cursor:
            rows = await cursor.fetchall()
            return [r[0] for r in rows]


async def clear_mistakes(user_id: int) -> None:
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("DELETE FROM mistakes WHERE user_id = ?", (user_id,))
        await db.commit()
