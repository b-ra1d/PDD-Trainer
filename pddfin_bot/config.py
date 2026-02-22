import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
DB_NAME = os.path.join(BASE_DIR, "pdd_bot.db")
