# PDD Trainer Bot

Учебный Telegram-бот для подготовки к экзамену ПДД.

## Функционал
- экзамен ПДД (20 вопросов, не более 2 ошибок)
- экзамен по ошибкам
- сохранение прогресса
- построение графика личного кабинета (статистика попыток)

## Команды
- /start — регистрация пользователя
- /exam — экзамен ПДД
- /exam_mistakes — экзамен по ошибкам пользователя
- /cabinet — личный кабинет
- /help — список команд

## Технологии
- Python 3.10+
- aiogram 3
- SQLite
- JSON
- matplotlib
- async / await

## Запуск
1. Установите зависимости:
   pip install aiogram aiosqlite matplotlib
2. Установите токен бота:
   Windows PowerShell: $env:BOT_TOKEN="YOUR_TOKEN"
   Linux/macOS: export BOT_TOKEN="YOUR_TOKEN"
3. Запустите:
   python bot.py

