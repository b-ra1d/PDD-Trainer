# PDD Trainer Bot

Учебный Telegram-бот для подготовки к экзамену ПДД на `aiogram 3` и `SQLite`.

## Функционал
- регистрация пользователя
- основной экзамен `/exam` (20 вопросов)
- экзамен по ошибкам `/exam_mistakes`
- личный кабинет `/cabinet` со статистикой
- хранение результатов в SQLite (`exam_results`)

## Логика экзамена
- в экзамене 20 вопросов
- при ответе сохраняются ошибки пользователя (для `/exam_mistakes`)
- результат попытки сохраняется в БД после завершения экзамена
- текущий порог сдачи в БД: `score >= 18`

## Команды
- `/start` — регистрация и приветствие
- `/exam` — основной экзамен
- `/exam_mistakes` — экзамен по ошибкам
- `/cabinet` — личный кабинет
- `/help` — список команд

## Структура данных
База данных: `pdd_bot.db`

Таблицы:
- `users (user_id, name)`
- `exam_results (id, user_id, score, total, passed, date)`
- `mistakes (user_id, question, correct_answer)`

## Технологии
- Python 3.10+
- aiogram 3
- aiosqlite
- SQLite
- JSON
- async/await

## Запуск
1. Установить зависимости:
```bash
pip install aiogram aiosqlite matplotlib
```

2. Указать токен бота:
```powershell
$env:BOT_TOKEN="YOUR_TOKEN"
```

3. Запустить проект:
```bash
python bot.py
```

## Проверка работы
1. Выполнить `/start`.
2. Пройти `/exam` до завершения.
3. Открыть `/cabinet` и проверить статистику.

## Просмотр БД вручную
```powershell
python -c "import sqlite3; c=sqlite3.connect('pdd_bot.db'); cur=c.cursor(); print(cur.execute('SELECT user_id, score, total, passed, date FROM exam_results ORDER BY id DESC LIMIT 10').fetchall()); c.close()"
```
