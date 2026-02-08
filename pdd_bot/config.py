import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

BOT_TOKEN = os.getenv("BOT_TOKEN","8259082776:AAEXx3BXiu3dGU80Q0SbgzGwzPe0e-YcgoA")
DB_PATH = os.getenv("DB_PATH", os.path.join(BASE_DIR, "pdd_bot_v2.db"))

if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN is not set. Export BOT_TOKEN env var.")
